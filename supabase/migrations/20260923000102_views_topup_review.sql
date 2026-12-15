-- 0102: views that keep growing after a clip was paid ("Masuk saldo").
-- Before: approval credited the views of that moment and set the clip to 'completed'; the auto-qualify sweep only
-- looked at 'tracking', so later views were tracked but never earned anything unless an admin re-typed them.
-- Now:
--   * the sweep also tops up 'completed' clips (same fraud filters as before; a suspicious jump is held, not paid);
--   * a top-up lands in the creator's balance as pending AND needs_review: it shows, it counts against the
--     campaign budget right away, but it is never released by the hold timer — an admin approves it (or rejects it);
--   * admin tab "Views naik" (admin_topups) lists both: top-ups waiting for approval, and held growth on paid clips.

alter table public.earnings add column if not exists needs_review boolean not null default false;
alter table public.submissions add column if not exists topup_blocked boolean not null default false;
create index if not exists earnings_needs_review_idx on public.earnings (submission_id) where needs_review;

-- qualify_views: same as before, but a paid ('completed') clip can be topped up too.
create or replace function private.qualify_views(p_submission_id uuid, p_metric_id uuid, p_qualified_views bigint, p_note text, p_allow_decrease boolean, p_actor uuid)
returns public.performance_snapshots language plpgsql security definer set search_path = public, extensions as $$
declare
  s public.submissions; c public.campaigns; mt public.content_metrics; snap public.performance_snapshots;
  v_payable_views bigint; v_target bigint; v_delta bigint; v_capped boolean := false;
  v_milestone bigint;
begin
  select * into s from public.submissions where id = p_submission_id for update;
  if not found then raise exception 'submission_not_found'; end if;
  if s.status not in ('tracking', 'completed') then raise exception 'submission_not_tracking:%', s.status; end if;
  select * into mt from public.content_metrics where id = p_metric_id and submission_id = s.id;
  if not found then raise exception 'metric_not_found'; end if;
  if p_qualified_views < 0 or p_qualified_views > mt.views then raise exception 'qualified_exceeds_raw'; end if;
  if p_qualified_views < s.qualified_views and not p_allow_decrease then raise exception 'decrease_requires_flag'; end if;
  if p_qualified_views < s.qualified_views and nullif(btrim(p_note), '') is null then raise exception 'reason_required'; end if;

  select * into c from public.campaigns where id = s.campaign_id for update;   -- serialises budget allocation

  v_payable_views := case when p_qualified_views >= c.min_views_to_qualify then p_qualified_views else 0 end;
  v_target := (v_payable_views * c.cpm) / 1000;                                 -- integer floor
  if c.content_type = 'challenge' then v_target := s.earned; end if;
  if c.max_earning_per_submission is not null then v_target := least(v_target, c.max_earning_per_submission); end if;
  v_delta := v_target - s.earned;
  if v_delta > 0 and not c.budget_override and v_delta > c.budget - c.earned then
    v_delta := greatest(c.budget - c.earned, 0);
    v_capped := true;
  end if;

  insert into public.performance_snapshots
    (submission_id, metric_id, raw_views, qualified_views, previous_qualified_views, budget_capped, note, computed_by)
  values (s.id, mt.id, mt.views, p_qualified_views, s.qualified_views, v_capped, p_note, p_actor)
  returning * into snap;

  if v_delta <> 0 then
    insert into public.earnings (creator_id, campaign_id, submission_id, snapshot_id, qualified_views_delta, cpm, amount, status, available_at)
    values (s.creator_id, c.id, s.id, snap.id, p_qualified_views - s.qualified_views, c.cpm, v_delta,
            case when v_delta > 0 then 'pending'::public.earning_status else 'available' end,
            case when v_delta > 0 then now() + make_interval(days => public.setting_int('earnings_hold_days')::int) else now() end);
    update public.campaigns set earned = earned + v_delta,
      status = case when not budget_override and earned + v_delta >= budget and status = 'active' then 'ending' else status end,
      status_reason = case when not budget_override and earned + v_delta >= budget and status = 'active' then 'budget_exhausted' else status_reason end
    where id = c.id;
  end if;

  update public.submissions set qualified_views = p_qualified_views, earned = earned + v_delta, auto_hold_reason = null, auto_hold_metric_id = null where id = s.id;
  perform public.recompute_tier(s.creator_id);

  if v_delta > 0 then
    perform public.notify(s.creator_id, 'earnings_update', 'Penghasilan bertambah',
      case when s.status = 'completed'
        then format('Views klipmu naik: +%s masuk saldo tertahan, cair setelah dicek tim TAPP.', public.format_idr(v_delta))
        else format('%s telah ditambahkan ke penghasilanmu.', public.format_idr(v_delta)) end,
      jsonb_build_object('submission_id', s.id, 'amount', v_delta));
  end if;
  select max(x) into v_milestone
  from jsonb_array_elements_text((select value from public.app_settings where key = 'view_milestones')) t(v), lateral (select v::bigint x) y
  where x > s.qualified_views and x <= p_qualified_views;
  if v_milestone is not null then
    perform public.notify(s.creator_id, 'performance_milestone', 'Milestone tercapai',
      format('Klip kamu mencapai %s qualified views.', case when v_milestone >= 1000000 then (v_milestone/1000000)::text || 'M'
                                                       else (v_milestone/1000)::text || 'K' end),
      jsonb_build_object('submission_id', s.id, 'milestone', v_milestone));
  end if;

  perform public.write_audit('performance.qualify', 'submission', s.id,
    jsonb_build_object('qualified_views', s.qualified_views, 'earned', s.earned),
    jsonb_build_object('qualified_views', p_qualified_views, 'earned', s.earned + v_delta),
    jsonb_build_object('snapshot_id', snap.id, 'budget_capped', v_capped, 'note', p_note, 'auto', p_actor is null));
  return snap;
end $$;
revoke all on function private.qualify_views(uuid, uuid, bigint, text, boolean, uuid) from public, anon, authenticated;

-- Fraud filters no longer judge views against follower count (small accounts go viral; that's the point of clipping).
create or replace function private.auto_qualify_hold(s public.submissions, m public.content_metrics)
returns text language plpgsql stable security definer set search_path = public, extensions as $$
declare
  cfg jsonb := coalesce((select value from public.app_settings where key = 'auto_qualify'), '{}'::jsonb);
  prev public.content_metrics; v_verified timestamptz; v_status public.creator_status;
  v_eng numeric; v_hours numeric; out text[] := '{}';
begin
  select status into v_status from public.creator_profiles where user_id = s.creator_id;
  if v_status is distinct from 'active' then out := array_append(out, 'akun creator tidak aktif'); end if;
  if s.content_state <> 'live' then out := array_append(out, 'postingan tidak tayang'); end if;
  select x.verified_at into v_verified from public.creator_platforms x
   where x.creator_id = s.creator_id and x.platform = s.platform order by x.verified_at desc nulls last, x.created_at limit 1;
  if coalesce((cfg->>'require_verified_account')::boolean, true) and v_verified is null then out := array_append(out, 'akun sosial belum diverifikasi'); end if;
  if m.views < s.qualified_views then out := array_append(out, 'views lebih kecil dari qualified sebelumnya'); end if;

  select * into prev from public.content_metrics where submission_id = s.id and captured_at < m.captured_at order by captured_at desc limit 1;
  if prev.id is not null then
    if m.views < prev.views then out := array_append(out, 'views turun dibanding data sebelumnya'); end if;
    v_hours := extract(epoch from (m.captured_at - prev.captured_at)) / 3600;
    if prev.views > 0 and m.views::numeric / prev.views >= coalesce((cfg->>'max_jump')::numeric, 10)
       and v_hours <= coalesce((cfg->>'jump_hours')::numeric, 24) then
      out := array_append(out, format('views naik %s× dalam %s jam', round(m.views::numeric / prev.views), greatest(1, round(v_hours))));
    end if;
  end if;
  if m.views >= coalesce((cfg->>'engagement_min_views')::bigint, 5000) then
    v_eng := (m.likes + m.comments + m.shares)::numeric / nullif(m.views, 0);
    if v_eng < coalesce((cfg->>'min_engagement')::numeric, 0.005) then out := array_append(out, format('engagement rendah (%s%%)', round(v_eng * 100, 2))); end if;
  end if;
  if exists (select 1 from public.submission_checks k where k.submission_id = s.id and k.posted_before_join) then
    out := array_append(out, 'diposting sebelum bergabung ke campaign');
  end if;
  out := out || private.view_pattern_flags(s, m);
  return nullif(array_to_string(out, '; '), '');
end $$;
update public.app_settings set value = value - 'max_views_per_follower' where key = 'auto_qualify';

-- Sweep: paid clips too. Their automatic top-ups wait for an admin (needs_review).
create or replace function public.auto_qualify_sweep(p_limit integer default 500, out qualified integer, out held integer)
returns record language plpgsql security definer set search_path = public, extensions as $$
declare r record; v_reason text; snap public.performance_snapshots;
begin
  qualified := 0; held := 0;
  if not coalesce((select (value->>'enabled')::boolean from public.app_settings where key = 'auto_qualify'), false) then return; end if;
  for r in
    select s.id as sid, m.id as mid
    from public.submissions s
    cross join lateral (select * from public.content_metrics x where x.submission_id = s.id order by x.captured_at desc, x.created_at desc limit 1) m
    where (s.status = 'tracking' or (s.status = 'completed' and not s.topup_blocked and m.views > s.qualified_views))
      and not exists (select 1 from public.performance_snapshots p where p.submission_id = s.id and p.metric_id = m.id)
      and s.auto_hold_metric_id is distinct from m.id
    order by m.captured_at
    limit p_limit
  loop
    declare s public.submissions; m public.content_metrics;
    begin
      select * into s from public.submissions where id = r.sid;
      select * into m from public.content_metrics where id = r.mid;
      v_reason := private.auto_qualify_hold(s, m);
      if v_reason is null then
        snap := private.qualify_views(s.id, m.id, m.views, 'Otomatis: lolos semua pengecekan', false, null);
        if s.status = 'completed' then
          update public.earnings set needs_review = true where snapshot_id = snap.id and amount > 0;
        end if;
        qualified := qualified + 1;
      else
        update public.submissions set auto_hold_reason = v_reason, auto_hold_metric_id = m.id, auto_hold_at = now() where id = s.id;
        held := held + 1;
      end if;
    exception when others then
      update public.submissions set auto_hold_reason = 'gagal diproses otomatis: ' || sqlerrm, auto_hold_metric_id = r.mid, auto_hold_at = now() where id = r.sid;
      held := held + 1;
    end;
  end loop;
end $$;

-- The hold timer never releases a top-up that waits for an admin.
create or replace function public.release_matured_earnings(p_creator uuid default null)
returns integer language plpgsql security definer set search_path = public, extensions as $$
declare n integer;
begin
  update public.earnings e set status = 'available'
  from public.submissions s
  where e.submission_id = s.id and e.status = 'pending' and not e.needs_review and e.available_at <= now()
    and (p_creator is null or e.creator_id = p_creator)
    and s.status in ('approved', 'tracking', 'completed') and s.content_state in ('live', 'unknown');
  get diagnostics n = row_count;
  return n;
end $$;

-- Manual credit by an admin also settles any top-up waiting for review (the admin just looked at it).
create or replace function public.admin_credit_submission(p_submission_id uuid, p_views bigint, p_note text default null)
returns public.submissions language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); s public.submissions; m public.content_metrics; v_before bigint; v_amount bigint;
        r public.submissions; v_title text;
begin
  if p_views is null or p_views < 0 then raise exception 'invalid_views'; end if;
  select * into s from public.submissions where id = p_submission_id for update;
  if not found then raise exception 'submission_not_found'; end if;
  if s.status not in ('approved', 'tracking', 'completed') then raise exception 'submission_not_payable:%', s.status; end if;
  if p_views < s.qualified_views then raise exception 'views_below_paid:%', s.qualified_views; end if;
  select coalesce(sum(amount), 0) into v_before from public.earnings where submission_id = s.id and status <> 'reversed';

  if s.status = 'completed' then update public.submissions set status = 'tracking' where id = s.id; end if;
  m := public.admin_record_metrics(s.id, p_views);
  perform private.qualify_views(s.id, m.id, p_views, coalesce(nullif(btrim(p_note), ''), 'Masuk saldo'), false, v_admin);

  update public.earnings set status = 'available', available_at = least(available_at, now()), needs_review = false
  where submission_id = s.id and status = 'pending' and payout_request_id is null;
  select coalesce(sum(amount), 0) into v_amount from public.earnings where submission_id = s.id and status <> 'reversed';

  update public.submissions set status = 'completed', topup_blocked = false where id = s.id returning * into r;
  if v_amount > v_before then
    select title into v_title from public.campaigns where id = s.campaign_id;
    perform public.notify(s.creator_id, 'earnings_update', format('Saldo masuk +%s', public.format_idr(v_amount - v_before)),
      format('Klipmu di %s diterima. Saldo bisa ditarik dari menu Saldo.', coalesce(v_title, 'campaign')),
      jsonb_build_object('submission_id', s.id, 'campaign_id', s.campaign_id, 'amount', v_amount - v_before));
  end if;
  perform public.write_audit('submission.credited', 'submission', s.id, null,
    jsonb_build_object('views', p_views, 'earned_total', v_amount));
  return r;
end $$;

-- "Views naik": paid clips with a top-up waiting for approval, or with growth the fraud filters held back.
create or replace function public.admin_topups()
returns table (submission_id uuid, creator_id uuid, creator_username text, creator_founding boolean, campaign_id uuid, campaign_title text,
               platform text, post_url text, cpm bigint, paid_views bigint, paid_amount bigint, latest_views bigint, last_metrics_at timestamptz,
               pending_views bigint, pending_amount bigint, pending_since timestamptz, hold_reason text, held_amount bigint)
language plpgsql stable security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return query
  with pend as (
    select e.submission_id sid, sum(e.qualified_views_delta)::bigint v, sum(e.amount)::bigint a, min(e.created_at) since
    from public.earnings e where e.needs_review and e.status = 'pending' group by e.submission_id
  )
  select s.id, s.creator_id, p.username, p.founding_clipper_at is not null, c.id, c.title, s.platform::text, s.post_url, c.cpm,
    (s.qualified_views - coalesce(pd.v, 0))::bigint, (s.earned - coalesce(pd.a, 0))::bigint, lm.views, s.last_metrics_at,
    coalesce(pd.v, 0), coalesce(pd.a, 0), pd.since,
    case when s.auto_hold_reason is not null and lm.views > s.qualified_views then s.auto_hold_reason end,
    case when s.auto_hold_reason is not null and lm.views > s.qualified_views
      then least((greatest(lm.views - s.qualified_views, 0) * c.cpm) / 1000,
                 coalesce(c.max_earning_per_submission - s.earned, (greatest(lm.views - s.qualified_views, 0) * c.cpm) / 1000))::bigint
      else 0 end
  from public.submissions s
  join public.campaigns c on c.id = s.campaign_id
  left join public.profiles p on p.id = s.creator_id
  left join pend pd on pd.sid = s.id
  left join lateral (select x.views from public.content_metrics x where x.submission_id = s.id order by x.captured_at desc, x.created_at desc limit 1) lm on true
  where s.status = 'completed' and not s.topup_blocked
    and (pd.sid is not null or (s.auto_hold_reason is not null and lm.views > s.qualified_views))
  order by p.founding_clipper_at is not null desc, coalesce(pd.since, s.auto_hold_at);
end $$;

-- Approve: waiting top-ups become withdrawable; held growth is credited at the latest views.
-- Reject (reason required): waiting top-ups are reversed (budget given back) and the clip stops topping up.
create or replace function public.admin_topup_decide(p_submission_ids uuid[], p_approve boolean, p_reason text default null)
returns integer language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); sid uuid; s public.submissions; v_amount bigint; v_views bigint; v_latest bigint;
        v_title text; n integer := 0;
begin
  if not p_approve and nullif(btrim(p_reason), '') is null then raise exception 'reason_required'; end if;
  foreach sid in array coalesce(p_submission_ids, '{}') loop
    select * into s from public.submissions where id = sid for update;
    if not found or s.status <> 'completed' then continue; end if;
    select title into v_title from public.campaigns where id = s.campaign_id;
    select coalesce(sum(amount), 0), coalesce(sum(qualified_views_delta), 0) into v_amount, v_views
    from public.earnings where submission_id = s.id and needs_review and status = 'pending';

    if p_approve then
      if v_amount > 0 then
        update public.earnings set status = 'available', available_at = least(available_at, now()), needs_review = false
        where submission_id = s.id and needs_review and status = 'pending' and payout_request_id is null;
        perform public.notify(s.creator_id, 'earnings_update', format('Saldo masuk +%s', public.format_idr(v_amount)),
          format('Tambahan views klipmu di %s sudah dicek. Saldo bisa ditarik dari menu Saldo.', coalesce(v_title, 'campaign')),
          jsonb_build_object('submission_id', s.id, 'campaign_id', s.campaign_id, 'amount', v_amount));
      end if;
      if s.auto_hold_reason is not null then
        select x.views into v_latest from public.content_metrics x where x.submission_id = s.id order by x.captured_at desc, x.created_at desc limit 1;
        if v_latest > s.qualified_views then
          perform public.admin_credit_submission(s.id, v_latest, 'Views naik disetujui');
        else
          update public.submissions set auto_hold_reason = null, auto_hold_metric_id = null where id = s.id;
        end if;
      end if;
    else
      if v_amount > 0 then
        update public.earnings set status = 'reversed', needs_review = false
        where submission_id = s.id and needs_review and status = 'pending' and payout_request_id is null;
        update public.submissions set earned = earned - v_amount, qualified_views = qualified_views - v_views where id = s.id;
        update public.campaigns set earned = greatest(earned - v_amount, 0),
          status = case when status = 'ending' and status_reason = 'budget_exhausted' and earned - v_amount < budget then 'active' else status end,
          status_reason = case when status = 'ending' and status_reason = 'budget_exhausted' and earned - v_amount < budget then null else status_reason end
        where id = s.campaign_id;
        perform public.recompute_tier(s.creator_id);
      end if;
      update public.submissions set topup_blocked = true, auto_hold_reason = null, auto_hold_metric_id = null where id = s.id;
      perform public.notify(s.creator_id, 'earnings_update', 'Tambahan views tidak dihitung',
        format('Tambahan views klipmu di %s tidak dihitung: %s', coalesce(v_title, 'campaign'), btrim(p_reason)),
        jsonb_build_object('submission_id', s.id, 'campaign_id', s.campaign_id));
    end if;
    perform public.write_audit(case when p_approve then 'topup.approve' else 'topup.reject' end, 'submission', s.id, null,
      jsonb_build_object('amount', v_amount, 'views', v_views, 'reason', p_reason));
    n := n + 1;
  end loop;
  return n;
end $$;

revoke all on function public.admin_topups() from public, anon;
revoke all on function public.admin_topup_decide(uuid[], boolean, text) from public, anon;
grant execute on function public.admin_topups() to authenticated;
grant execute on function public.admin_topup_decide(uuid[], boolean, text) to authenticated;
