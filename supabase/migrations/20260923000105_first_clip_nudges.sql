-- 0105
-- Join → first clip funnel:
-- 1) First-clip reminder in three steps (24 hours, 72 hours, 7 days after joining) instead of one at 48 hours.
--    Each step goes out once per creator and campaign (in-app + push, and email when confirmed); it stops as soon as a clip is in.
-- 2) log_event(): the app records the steps between joining and submitting (guide opened, source downloaded,
--    caption copied, "Nanti saja") in product_events, so the drop-off can be seen per step. Whitelisted names only,
--    one row per user, event and campaign per 10 minutes.

create or replace function public.send_first_clip_reminders() returns integer
language plpgsql security definer set search_path = public, extensions as $$
declare n integer := 0; r record; v_step int; v_title text; v_body text;
begin
  for r in
    select c.id, c.title, cc.creator_id, u.email, u.email_confirmed_at, p.full_name,
           coalesce(cc.joined_at, cc.created_at) as since,
           (select count(*) from public.notifications x where x.user_id = cc.creator_id and x.type = 'first_clip_reminder'
              and x.data->>'campaign_id' = c.id::text) as sent
    from public.campaign_creators cc
    join public.campaigns c on c.id = cc.campaign_id and c.status = 'active'
    join public.profiles p on p.id = cc.creator_id
    left join auth.users u on u.id = cc.creator_id
    where cc.status = 'joined'
      and coalesce(cc.joined_at, cc.created_at) <= now() - interval '24 hours'
      and coalesce(cc.joined_at, cc.created_at) >  now() - interval '14 days'
      and coalesce(c.submission_deadline, c.ends_at, now() + interval '1 day') > now() + interval '12 hours'
      and not exists (select 1 from public.submissions s where s.campaign_id = c.id and s.creator_id = cc.creator_id)
  loop
    -- Due step: 1 after 24h, 2 after 72h, 3 after 7 days. Skip when this step (or a later one) already went out.
    v_step := case when r.since <= now() - interval '7 days' then 3 when r.since <= now() - interval '72 hours' then 2 else 1 end;
    if r.sent >= v_step then continue; end if;
    v_step := r.sent + 1;   -- never skip a step; a late joiner of the old 48h rule continues from where it left off
    if v_step = 2 and r.since > now() - interval '72 hours' then continue; end if;
    if v_step = 3 and r.since > now() - interval '7 days' then continue; end if;
    v_title := case v_step when 1 then 'Klip pertamamu ditunggu' when 2 then 'Konten sumbernya sudah siap' else 'Masih mau ikut campaign ini?' end;
    v_body := case v_step
      when 1 then format('Kamu sudah gabung %s. Unduh konten sumber, posting klipnya, lalu tempel link videonya di Ambil Campaign.', r.title)
      when 2 then format('Belum ada klip di %s. Satu klip cukup untuk mulai: ambil potongan terbaik dari konten sumber, posting, lalu tempel link-nya.', r.title)
      else format('%s masih berjalan. Kirim klip pertamamu sebelum budget-nya habis.', r.title) end;
    perform public.notify(r.creator_id, 'first_clip_reminder', v_title, v_body, jsonb_build_object('campaign_id', r.id, 'step', v_step));
    if r.email_confirmed_at is not null and v_step <> 2 then
      perform public.send_app_email('first_clip_reminder', r.email,
        jsonb_build_object('name', r.full_name, 'campaign', r.title, 'campaign_id', r.id, 'step', v_step),
        'first_clip:' || r.id || ':' || r.creator_id || case when v_step = 1 then '' else ':' || v_step end);
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke execute on function public.send_first_clip_reminders() from public, anon, authenticated;

do $$
begin
  if to_regclass('cron.job') is null then return; end if;
  -- Twice a day so the 24-hour step lands close to 24 hours after joining.
  perform cron.unschedule(jobid) from cron.job where jobname = 'first-clip-reminders';
  execute $cmd$ select cron.schedule('first-clip-reminders', '37 4,12 * * *', 'select public.send_first_clip_reminders()') $cmd$; -- 11:37 & 19:37 WIB
end $$;

create or replace function public.log_event(p_event text, p_props jsonb default '{}') returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid(); v_props jsonb := coalesce(p_props, '{}'); v_cid text;
begin
  if v_uid is null or p_event not in ('guide_opened', 'source_downloaded', 'caption_copied', 'take_later', 'post_steps_viewed') then return; end if;
  -- Keep only small scalar props.
  select coalesce(jsonb_object_agg(k, v), '{}') into v_props from jsonb_each(v_props) as e(k, v)
   where jsonb_typeof(v) in ('string', 'number', 'boolean') and length(v::text) <= 120 and k ~ '^[a-z_]{1,32}$';
  v_cid := v_props->>'campaign_id';
  if exists (select 1 from public.product_events x where x.user_id = v_uid and x.event = p_event
               and coalesce(x.properties->>'campaign_id', '') = coalesce(v_cid, '') and x.created_at > now() - interval '10 minutes') then return; end if;
  insert into public.product_events (user_id, event, properties) values (v_uid, p_event, v_props);
end $$;
revoke execute on function public.log_event(text, jsonb) from public, anon;
grant execute on function public.log_event(text, jsonb) to authenticated;
