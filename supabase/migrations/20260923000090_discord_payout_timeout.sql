-- The recap function renders an image; a cold start (fonts + wasm) can pass 30s, so pg_net gave up
-- while the post still went out. Wait up to 2 minutes so the admin status reflects the real result.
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
      timeout_milliseconds := 120000)$q$
    into v_id using v_url, jsonb_build_object('day', p_day, 'force', p_force);
  update private.discord_config set payout_last_request = v_id, payout_last_sent_at = now();
  return v_id;
end $$;
