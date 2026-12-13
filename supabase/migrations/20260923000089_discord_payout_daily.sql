-- TAPP · 0089 · Daily payout recap to a Discord channel.
-- Every day at 19.00 WIB the discord-payout Edge Function posts that day's numbers (qualified views, clips uploaded,
-- creators who earned, total creator earnings) with a TAPP-styled image to its own webhook (the #payout channel),
-- separate from the campaign webhook. Days with no activity are skipped. Admins set the webhook and can send a test.

alter table private.discord_config add column if not exists payout_webhook_url text;
alter table private.discord_config add column if not exists payout_enabled boolean not null default true;
alter table private.discord_config add column if not exists payout_last_request bigint;
alter table private.discord_config add column if not exists payout_last_sent_at timestamptz;

insert into public.app_settings (key, value) values ('discord_payout_url', to_jsonb('https://njffqsbddzztfxxbavpp.supabase.co/functions/v1/discord-payout'::text))
on conflict (key) do nothing;

-- Numbers for one WIB day plus the 7 days of views ending that day (for the sparkline).
create or replace function private.payout_day_stats(p_day date) returns jsonb
language sql stable security definer set search_path = public as $$
  with b as (select (p_day::timestamp at time zone 'Asia/Jakarta') as t0, ((p_day + 1)::timestamp at time zone 'Asia/Jakarta') as t1)
  select jsonb_build_object(
    'day', p_day,
    'views', (select coalesce(sum(greatest(ps.qualified_views - coalesce(ps.previous_qualified_views, 0), 0)), 0)
              from performance_snapshots ps, b where ps.created_at >= b.t0 and ps.created_at < b.t1),
    'clips', (select count(*) from submissions s, b where s.created_at >= b.t0 and s.created_at < b.t1),
    'creators', (select count(distinct e.creator_id) from earnings e, b where e.created_at >= b.t0 and e.created_at < b.t1 and e.amount > 0),
    'earned', (select coalesce(sum(e.amount), 0) from earnings e, b where e.created_at >= b.t0 and e.created_at < b.t1 and e.amount > 0))
$$;
revoke execute on function private.payout_day_stats(date) from public, anon, authenticated;

-- Called by the Edge Function (service role): the day's numbers, the week's views, and where to post.
create or replace function public.discord_payout_payload(p_day date) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare cfg private.discord_config; v jsonb;
begin
  select * into cfg from private.discord_config;
  v := private.payout_day_stats(p_day);
  return v || jsonb_build_object(
    'webhook_url', case when cfg.payout_enabled then cfg.payout_webhook_url end,
    'mention_all', cfg.mention_all,
    'week', (select jsonb_agg((private.payout_day_stats(d::date)->>'views')::bigint order by d)
             from generate_series(p_day - 6, p_day, interval '1 day') d));
end $$;
revoke execute on function public.discord_payout_payload(date) from public, anon, authenticated;
grant execute on function public.discord_payout_payload(date) to service_role;

-- Ask the Edge Function to post one day's recap. p_force posts even when the day had no activity (admin test).
create or replace function private.discord_payout_dispatch(p_day date, p_force boolean) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_url text; v_id bigint;
begin
  select * into cfg from private.discord_config;
  if cfg.payout_webhook_url is null or not cfg.payout_enabled then return null; end if;
  v_url := (select value #>> '{}' from public.app_settings where key = 'discord_payout_url');
  if v_url is null or to_regproc('net.http_post') is null or to_regclass('vault.decrypted_secrets') is null then return 0; end if;
  execute $q$select net.http_post(url := $1, body := $2,
      headers := jsonb_build_object('Content-Type', 'application/json',
        'x-dispatch-secret', (select decrypted_secret from vault.decrypted_secrets where name = 'fetch_metrics_secret')),
      timeout_milliseconds := 30000)$q$
    into v_id using v_url, jsonb_build_object('day', p_day, 'force', p_force);
  update private.discord_config set payout_last_request = v_id, payout_last_sent_at = now();
  return v_id;
end $$;
revoke execute on function private.discord_payout_dispatch(date, boolean) from public, anon, authenticated;

create or replace function private.discord_payout_daily() returns void
language sql security definer set search_path = public as $$
  select private.discord_payout_dispatch((now() at time zone 'Asia/Jakarta')::date, false);
$$;
revoke execute on function private.discord_payout_daily() from public, anon, authenticated;

-- Admin: status, webhook, test.
create or replace function public.admin_discord_payout_status() returns jsonb
language plpgsql volatile security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_code int; v_err text;
begin
  perform public.assert_admin();
  select * into cfg from private.discord_config;
  if to_regclass('net._http_response') is not null and cfg.payout_last_request is not null then
    execute 'select status_code, error_msg from net._http_response where id = $1' into v_code, v_err using cfg.payout_last_request;
  end if;
  return jsonb_build_object('connected', cfg.payout_webhook_url is not null, 'enabled', cfg.payout_enabled,
    'webhook_hint', case when cfg.payout_webhook_url is not null then '…' || right(cfg.payout_webhook_url, 6) end,
    'last_sent_at', cfg.payout_last_sent_at, 'last_status', v_code, 'last_error', v_err,
    'today', private.payout_day_stats((now() at time zone 'Asia/Jakarta')::date));
end $$;

-- p_url: null keeps the current webhook, '' removes it.
create or replace function public.admin_set_discord_payout(p_url text, p_enabled boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); v_url text := btrim(p_url);
begin
  if v_url is not null and v_url <> '' and v_url !~ '^https://(discord\.com|discordapp\.com|canary\.discord\.com|ptb\.discord\.com)/api/webhooks/[0-9]+/[A-Za-z0-9_-]+$' then
    raise exception 'discord_webhook_invalid';
  end if;
  update private.discord_config set
    payout_webhook_url = case when v_url is null then payout_webhook_url when v_url = '' then null else v_url end,
    payout_enabled = coalesce(p_enabled, payout_enabled), updated_at = now();
  perform public.write_audit('settings.discord_payout', 'app_setting', null, null,
    jsonb_build_object('webhook_changed', v_url is not null, 'enabled', p_enabled));
  return public.admin_discord_payout_status();
end $$;

create or replace function public.admin_discord_payout_test() returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare v_id bigint;
begin
  perform public.assert_admin();
  v_id := private.discord_payout_dispatch((now() at time zone 'Asia/Jakarta')::date, true);
  if v_id is null then raise exception 'discord_not_connected'; end if;
  return v_id;
end $$;

revoke execute on function public.admin_discord_payout_status(), public.admin_set_discord_payout(text, boolean), public.admin_discord_payout_test() from public, anon;
grant execute on function public.admin_discord_payout_status(), public.admin_set_discord_payout(text, boolean), public.admin_discord_payout_test() to authenticated;

do $$ begin
  if exists (select 1 from pg_extension where extname = 'pg_cron') then
    execute $cmd$ select cron.unschedule(jobid) from cron.job where jobname = 'discord-payout-daily' $cmd$;
    execute $cmd$ select cron.schedule('discord-payout-daily', '0 12 * * *', 'select private.discord_payout_daily()') $cmd$;   -- 19.00 WIB
  end if;
end $$;
