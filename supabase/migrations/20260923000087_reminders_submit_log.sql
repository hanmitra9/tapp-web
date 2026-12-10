-- TAPP · 0087 · Creator nudges + submit-failure log + verification step in the admin funnel.
--   1. First-clip reminder: joined a campaign 48h+ ago, no clip yet → notification + email (once per campaign).
--   2. Verification reminder: no verified social account 3 days after onboarding → notification + email,
--      once at day 3 and once more a week later.
--   3. submit_failures: what went wrong when a creator tried to add or submit a clip (admin-only read),
--      counted in the admin daily digest.
--   4. admin_creator_funnel gains `account_verified`.

set search_path = public, extensions;

-- ─────────────────────────────── 1. First-clip reminder ───────────────────────────────
create or replace function public.send_first_clip_reminders() returns integer
language plpgsql security definer set search_path = public, extensions as $$
declare n integer := 0; r record;
begin
  for r in
    select c.id, c.title, cc.creator_id, u.email, u.email_confirmed_at, p.full_name
    from public.campaign_creators cc
    join public.campaigns c on c.id = cc.campaign_id and c.status = 'active'
    join public.profiles p on p.id = cc.creator_id
    left join auth.users u on u.id = cc.creator_id
    where cc.status = 'joined'
      and coalesce(cc.joined_at, cc.created_at) <= now() - interval '48 hours'
      and coalesce(cc.joined_at, cc.created_at) >  now() - interval '14 days'
      and coalesce(c.submission_deadline, c.ends_at, now() + interval '1 day') > now() + interval '12 hours'
      and not exists (select 1 from public.submissions s where s.campaign_id = c.id and s.creator_id = cc.creator_id)
      and not exists (select 1 from public.notifications x where x.user_id = cc.creator_id and x.type = 'first_clip_reminder'
                      and x.data->>'campaign_id' = c.id::text)
  loop
    perform public.notify(r.creator_id, 'first_clip_reminder', 'Klip pertamamu ditunggu',
      format('Kamu sudah gabung %s tapi belum kirim klip. Posting videonya, lalu pilih dari Ambil Campaign supaya views-mu mulai dihitung.', r.title),
      jsonb_build_object('campaign_id', r.id));
    if r.email_confirmed_at is not null then
      perform public.send_app_email('first_clip_reminder', r.email,
        jsonb_build_object('name', r.full_name, 'campaign', r.title, 'campaign_id', r.id),
        'first_clip:' || r.id || ':' || r.creator_id);
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke execute on function public.send_first_clip_reminders() from public, anon, authenticated;

-- ─────────────────────────────── 2. Verification reminder ───────────────────────────────
create or replace function public.send_verify_reminders() returns integer
language plpgsql security definer set search_path = public, extensions as $$
declare n integer := 0; r record; v_step int;
begin
  for r in
    select cp.user_id, coalesce(cp.onboarding_completed_at, cp.created_at) as since, u.email, u.email_confirmed_at, p.full_name,
           (select count(*) from public.notifications x where x.user_id = cp.user_id and x.type = 'verify_reminder') as sent,
           (select max(created_at) from public.notifications x where x.user_id = cp.user_id and x.type = 'verify_reminder') as last_at
    from public.creator_profiles cp
    join public.profiles p on p.id = cp.user_id
    left join auth.users u on u.id = cp.user_id
    where cp.status in ('verified', 'active')
      and coalesce(cp.onboarding_completed_at, cp.created_at) <= now() - interval '3 days'
      and not exists (select 1 from public.creator_platforms x where x.creator_id = cp.user_id and x.verified_at is not null)
  loop
    if r.sent >= 2 then continue; end if;
    if r.sent = 1 and r.last_at > now() - interval '7 days' then continue; end if;
    v_step := r.sent + 1;
    perform public.notify(r.user_id, 'verify_reminder', 'Verifikasi akunmu dulu',
      'Tempel kode TAPP di bio TikTok, Instagram, atau YouTube-mu, lalu tekan Cek. Setelah terverifikasi kamu bisa ambil campaign.',
      jsonb_build_object('step', v_step));
    if r.email_confirmed_at is not null then
      perform public.send_app_email('verify_reminder', r.email,
        jsonb_build_object('name', r.full_name, 'step', v_step), 'verify_reminder:' || r.user_id || ':' || v_step);
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke execute on function public.send_verify_reminders() from public, anon, authenticated;

do $$
begin
  if to_regclass('cron.job') is null then return; end if;
  perform cron.unschedule(jobid) from cron.job where jobname in ('first-clip-reminders', 'verify-reminders');
  execute $cmd$ select cron.schedule('first-clip-reminders', '37 4 * * *', 'select public.send_first_clip_reminders()') $cmd$; -- 11:37 WIB
  execute $cmd$ select cron.schedule('verify-reminders', '47 3 * * *', 'select public.send_verify_reminders()') $cmd$;          -- 10:47 WIB
end $$;

-- ─────────────────────────────── 3. Submit-failure log ───────────────────────────────
create table if not exists public.submit_failures (
  id          bigint generated always as identity primary key,
  user_id     uuid references public.profiles(id) on delete cascade,
  campaign_id uuid references public.campaigns(id) on delete set null,
  stage       text not null check (stage in ('link', 'submit')),
  reason      text not null,
  url         text,
  created_at  timestamptz not null default now()
);
create index if not exists submit_failures_created_idx on public.submit_failures(created_at desc);
create index if not exists submit_failures_user_idx on public.submit_failures(user_id, created_at desc);
alter table public.submit_failures enable row level security;
revoke all on public.submit_failures from anon, authenticated;
grant select on public.submit_failures to authenticated;
drop policy if exists submit_failures_admin on public.submit_failures;
create policy submit_failures_admin on public.submit_failures for select to authenticated using (public.is_admin());

-- Called by the app when adding a link or submitting fails. Capped per user per day so it can't be used to flood.
create or replace function public.log_submit_failure(p_campaign uuid, p_stage text, p_reason text, p_url text default null) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid();
begin
  if v_uid is null or p_stage not in ('link', 'submit') or coalesce(btrim(p_reason), '') = '' then return; end if;
  if (select count(*) from public.submit_failures where user_id = v_uid and created_at > now() - interval '1 day') >= 50 then return; end if;
  insert into public.submit_failures (user_id, campaign_id, stage, reason, url)
  values (v_uid, (select id from public.campaigns where id = p_campaign), p_stage, left(p_reason, 300), left(p_url, 500));
end $$;
revoke execute on function public.log_submit_failure(uuid, text, text, text) from public, anon;
grant execute on function public.log_submit_failure(uuid, text, text, text) to authenticated;

create or replace view public.admin_submit_failures with (security_invoker = true) as
select f.id, f.created_at, f.stage, f.reason, f.url, f.user_id, p.username, p.full_name, f.campaign_id, c.title as campaign
from public.submit_failures f
left join public.profiles p on p.id = f.user_id
left join public.campaigns c on c.id = f.campaign_id
where f.created_at > now() - interval '30 days';
grant select on public.admin_submit_failures to authenticated;

-- Digest: add failed submit attempts (last 24h) and send when there are any.
create or replace function private.admin_digest_data() returns jsonb
language sql stable security definer set search_path = public, extensions as $$
  select jsonb_build_object(
    'held', (select count(*) from public.submissions where status = 'tracking' and auto_hold_reason is not null),
    'held_value', (select coalesce(sum(greatest(coalesce(lm.views, 0) - s.qualified_views, 0) * c.cpm / 1000), 0)
                   from public.submissions s join public.campaigns c on c.id = s.campaign_id
                   left join lateral (select views from public.content_metrics x where x.submission_id = s.id order by captured_at desc limit 1) lm on true
                   where s.status = 'tracking' and s.auto_hold_reason is not null),
    'pending_review', (select count(*) from public.submissions where status = 'pending_review'),
    'flagged', (select count(*) from public.submissions where status = 'flagged'),
    'payouts', (select count(*) from public.payout_requests where status in ('requested', 'reviewing', 'approved', 'processing')),
    'payouts_total', (select coalesce(sum(amount), 0) from public.payout_requests where status in ('requested', 'reviewing', 'approved', 'processing')),
    'low_budget', (select coalesce(jsonb_agg(jsonb_build_object('title', c.title, 'left_pct', round(100 - c.earned * 100.0 / nullif(c.budget, 0)))
                   order by c.earned::numeric / nullif(c.budget, 0) desc), '[]'::jsonb)
                   from public.campaigns c where c.status = 'active' and not c.budget_override and c.budget > 0 and c.earned >= c.budget * 0.85),
    'creators_to_review', (select count(*) from public.creator_profiles where status = 'verified'),
    'submit_failures', (select count(*) from public.submit_failures where created_at > now() - interval '1 day'),
    'submit_failure_users', (select count(distinct user_id) from public.submit_failures where created_at > now() - interval '1 day'),
    'submit_failure_top', (select coalesce(jsonb_agg(jsonb_build_object('reason', reason, 'n', n) order by n desc), '[]'::jsonb)
                           from (select reason, count(*) n from public.submit_failures where created_at > now() - interval '1 day'
                                 group by reason order by count(*) desc limit 3) t))
$$;
revoke execute on function private.admin_digest_data() from public, anon, authenticated;

create or replace function private.admin_daily_digest() returns integer
language plpgsql security definer set search_path = public, extensions as $$
declare d jsonb := private.admin_digest_data(); v_admin text; n int := 0; v_day text := to_char(now() at time zone 'Asia/Jakarta', 'YYYY-MM-DD');
begin
  if (d->>'held')::int + (d->>'pending_review')::int + (d->>'flagged')::int + (d->>'payouts')::int
     + jsonb_array_length(d->'low_budget') + (d->>'creators_to_review')::int + (d->>'submit_failures')::int = 0 then return 0; end if;
  for v_admin in select x from public.app_settings s, jsonb_array_elements_text(s.value) x where s.key = 'admin_emails' loop
    perform public.send_app_email('admin_daily_digest', v_admin, d || jsonb_build_object('day', v_day), 'admin_digest:' || v_day || ':' || v_admin);
    n := n + 1;
  end loop;
  return n;
end $$;
revoke execute on function private.admin_daily_digest() from public, anon, authenticated;

-- ─────────────────────────────── 4. Funnel: verified account step ───────────────────────────────
create or replace view public.admin_creator_funnel with (security_invoker = true) as
select
  (select count(*) from public.profiles where role = 'creator')                                                    as signed_up,
  (select count(*) from public.creator_profiles where onboarding_completed_at is not null)                         as onboarded,
  (select count(*) from public.creator_profiles where status = 'active')                                           as approved,
  (select count(distinct creator_id) from public.campaign_creators)                                                as joined_campaign,
  (select count(distinct creator_id) from public.submissions)                                                      as submitted,
  (select count(distinct creator_id) from public.submissions where status in ('approved','tracking','completed'))  as approved_submission,
  (select count(distinct creator_id) from public.earnings where amount > 0)                                        as earned,
  (select count(distinct creator_id) from public.payout_requests where status = 'paid')                            as paid_out,
  (select count(distinct creator_id) from public.creator_platforms where verified_at is not null)                  as account_verified;
grant select on public.admin_creator_funnel to authenticated;
