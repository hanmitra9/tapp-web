-- TAPP · 0098 · Views milestones from live views (with earnings estimate) + per-friend referral progress.

-- 1. Milestones follow the views the bot reads (content_metrics / submission_checks), not the later qualified views,
--    so the creator hears it while the clip is hot. The old qualified-views milestone (view_milestones) is switched off
--    so nobody gets the same milestone twice.
insert into public.app_settings (key, value) values ('live_view_milestones', '[1000, 10000, 50000, 100000, 250000, 500000, 1000000]')
on conflict (key) do nothing;
update public.app_settings set value = '[]'::jsonb, updated_at = now() where key = 'view_milestones';

create or replace function private.maybe_view_milestone(p_submission uuid, p_old bigint, p_new bigint) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare s public.submissions; c public.campaigns; v_m bigint; v_est bigint; v_label text;
begin
  if p_new is null or p_new <= coalesce(p_old, 0) then return; end if;
  select * into s from public.submissions where id = p_submission;
  if not found or s.status not in ('approved', 'tracking', 'completed') then return; end if;
  select max(x) into v_m
  from jsonb_array_elements_text(coalesce((select value from public.app_settings where key = 'live_view_milestones'), '[]')) t(v),
       lateral (select v::bigint x) y
  where x > coalesce(p_old, 0) and x <= p_new;
  if v_m is null then return; end if;
  if exists (select 1 from public.notifications n where n.user_id = s.creator_id and n.type = 'performance_milestone'
             and n.data->>'submission_id' = s.id::text and (n.data->>'milestone')::bigint >= v_m) then return; end if;
  select * into c from public.campaigns where id = s.campaign_id;
  v_label := case when v_m >= 1000000 then (v_m / 1000000)::text || 'JT' when v_m >= 1000 then (v_m / 1000)::text || 'RB' else v_m::text end;
  v_est := case when c.content_type = 'challenge' or p_new < coalesce(c.min_views_to_qualify, 0) then null
                else least((p_new * c.cpm) / 1000, coalesce(c.max_earning_per_submission, (p_new * c.cpm) / 1000)) end;
  perform public.notify(s.creator_id, 'performance_milestone', format('Klipmu tembus %s views', v_label),
    case when v_est > 0 then format('Klip di %s sudah %s views. Estimasi penghasilan %s (final setelah views diverifikasi).',
                                    c.title, replace(to_char(p_new, 'FM999,999,999,999'), ',', '.'), public.format_idr(v_est))
         else format('Klip di %s sudah %s views. Terus dorong biar makin jauh.', c.title, replace(to_char(p_new, 'FM999,999,999,999'), ',', '.')) end,
    jsonb_build_object('submission_id', s.id, 'campaign_id', c.id, 'milestone', v_m, 'estimate', v_est));
end $$;
revoke execute on function private.maybe_view_milestone(uuid, bigint, bigint) from public, anon, authenticated;

create or replace function private.on_metric_milestone() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
declare v_old bigint;
begin
  if tg_table_name = 'content_metrics' then
    select max(views) into v_old from public.content_metrics where submission_id = new.submission_id and id <> new.id;
  else
    v_old := case when tg_op = 'UPDATE' then old.views else null end;
    v_old := greatest(coalesce(v_old, 0), coalesce((select max(views) from public.content_metrics where submission_id = new.submission_id), 0));
  end if;
  perform private.maybe_view_milestone(new.submission_id, v_old, new.views);
  return null;
exception when others then
  return null;   -- a notification problem must never block recording views
end $$;

drop trigger if exists content_metrics_milestone on public.content_metrics;
create trigger content_metrics_milestone after insert on public.content_metrics
  for each row execute function private.on_metric_milestone();
drop trigger if exists submission_checks_milestone on public.submission_checks;
create trigger submission_checks_milestone after insert or update of views on public.submission_checks
  for each row execute function private.on_metric_milestone();

-- 2. Referral: each friend shows how far they are (accepted clips out of 3, first withdrawal paid).
create or replace function public.my_referral() returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid(); v_code text;
begin
  if v_uid is null then raise exception 'not_authenticated'; end if;
  select referral_code into v_code from public.profiles where id = v_uid for update;
  if v_code is null then
    v_code := private.new_referral_code();
    update public.profiles set referral_code = v_code where id = v_uid;
  end if;
  return jsonb_build_object(
    'code', v_code,
    'bonus', private.setting_num('referral_bonus_idr', 20000)::bigint,
    'invited', (select count(*) from public.referrals where referrer_id = v_uid),
    'rewarded', (select count(*) from public.referral_rewards where referrer_id = v_uid),
    'available', (select coalesce(sum(amount), 0) from public.referral_rewards where referrer_id = v_uid and status = 'available'),
    'earned', (select coalesce(sum(amount), 0) from public.referral_rewards where referrer_id = v_uid),
    'friends', coalesce((
      select jsonb_agg(jsonb_build_object(
        'name', coalesce(p.full_name, p.username, 'Creator'),
        'joined_at', r.created_at,
        'rewarded', exists (select 1 from public.referral_rewards w where w.referee_id = r.referee_id),
        'clips', least(3, (select count(*) from public.submissions s where s.creator_id = r.referee_id and s.status in ('approved', 'tracking', 'completed'))),
        'paid', exists (select 1 from public.payout_requests q where q.creator_id = r.referee_id and q.status = 'paid'))
        order by r.created_at desc)
      from public.referrals r join public.profiles p on p.id = r.referee_id
      where r.referrer_id = v_uid), '[]'::jsonb)
  );
end $$;
