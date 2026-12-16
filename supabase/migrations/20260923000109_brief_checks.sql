-- 0109: every submitted clip is checked against its campaign brief (each do / don't / rule) by the brief-check
-- function (Gemini watches the video). Results are for admins only; nothing is approved or rejected automatically.

create table if not exists public.submission_brief_checks (
  submission_id uuid primary key references public.submissions(id) on delete cascade,
  campaign_id   uuid not null references public.campaigns(id) on delete cascade,
  verdict       text not null check (verdict in ('pass', 'fail', 'unsure', 'error')),
  items         jsonb not null default '[]'::jsonb,   -- [{ rule, kind: do|dont|rule|meta, verdict: ok|fail|unsure, reason }]
  summary       text,
  watched       boolean not null default false,       -- false: the video could not be opened, only the post data was judged
  model         text,
  attempts      integer not null default 0,
  error         text,
  checked_at    timestamptz not null default now()
);
create index if not exists submission_brief_checks_campaign on public.submission_brief_checks (campaign_id, verdict);

alter table public.submission_brief_checks enable row level security;
revoke all on public.submission_brief_checks from anon, authenticated;
grant select on public.submission_brief_checks to authenticated;
drop policy if exists submission_brief_checks_admin on public.submission_brief_checks;
create policy submission_brief_checks_admin on public.submission_brief_checks for select to authenticated using (public.is_admin());

-- Clips the sweep should check now: every submission, newest first, once the post check has run (or 15 minutes
-- have passed). Failed attempts are retried hourly, three times at most.
create or replace function public.due_brief_checks(p_limit integer default 2) returns setof uuid
language sql stable security definer set search_path = public as $$
  select s.id from public.submissions s
  left join public.submission_brief_checks b on b.submission_id = s.id
  left join public.submission_checks c on c.submission_id = s.id
  where (b.submission_id is null or (b.verdict = 'error' and b.attempts < 3 and b.checked_at < now() - interval '1 hour'))
    and (c.submission_id is not null or s.created_at < now() - interval '15 minutes')
  order by (b.submission_id is null) desc, s.created_at desc
  limit greatest(1, least(p_limit, 10))
$$;
revoke execute on function public.due_brief_checks(integer) from public, anon, authenticated;
grant execute on function public.due_brief_checks(integer) to service_role;

insert into public.app_settings (key, value)
values ('brief_check_url', to_jsonb('https://njffqsbddzztfxxbavpp.supabase.co/functions/v1/brief-check'::text))
on conflict (key) do nothing;

-- Every 10 minutes, 2 clips per run (watching a video takes up to a minute). Same shared secret as fetch-metrics.
do $$
begin
  if to_regclass('cron.job') is null then return; end if;
  perform cron.unschedule(jobid) from cron.job where jobname = 'brief-check-sweep';
  execute $cmd$ select cron.schedule('brief-check-sweep', '3-59/10 * * * *', $job$
    select net.http_post(
      url := (select value #>> '{}' from public.app_settings where key = 'brief_check_url'),
      body := '{"sweep":true}'::jsonb,
      headers := jsonb_build_object('Content-Type', 'application/json',
        'x-dispatch-secret', (select decrypted_secret from vault.decrypted_secrets where name = 'fetch_metrics_secret')),
      timeout_milliseconds := 300000)
  $job$) $cmd$;
end $$;
