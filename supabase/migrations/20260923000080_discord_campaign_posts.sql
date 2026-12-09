-- TAPP · 0080 · New campaigns posted to Discord.
-- The admin pastes a Discord channel webhook (Admin → Pengumuman → Discord). From then on, every campaign that goes
-- active is posted to that channel once: title, rate (or prize pool), platforms, minimum views, per-clip cap, banner,
-- and a link to the campaign. The admin can also send a test message or (re)post any active campaign by hand.
-- The webhook URL is a secret, so it lives in a private table (app_settings is readable by every signed-in user).

set search_path = public, extensions;

create table if not exists private.discord_config (
  id            boolean primary key default true check (id),
  webhook_url   text,
  mention_all   boolean not null default false,
  enabled       boolean not null default true,
  last_request  bigint,                  -- pg_net request id of the last post, to read its result
  last_sent_at  timestamptz,
  updated_at    timestamptz not null default now()
);
insert into private.discord_config (id) values (true) on conflict (id) do nothing;
revoke all on private.discord_config from public, anon, authenticated;

alter table public.campaigns add column if not exists discord_posted_at timestamptz;

-- The message for one campaign (Discord webhook JSON).
create or replace function private.discord_campaign_payload(c public.campaigns) returns jsonb
language plpgsql stable security definer set search_path = public, extensions as $$
declare
  v_app text := coalesce(nullif(rtrim((select value #>> '{}' from public.app_settings where key = 'app_url'), '/'), ''), 'https://tappcreators.com');
  v_plat text; v_mention boolean; v_fields jsonb; v_desc text;
begin
  select string_agg(case k.platform::text when 'tiktok' then 'TikTok' when 'instagram' then 'Instagram' when 'youtube' then 'YouTube' else initcap(k.platform::text) end, ' · ' order by k.platform::text)
    into v_plat from public.campaign_platforms k where k.campaign_id = c.id;
  select mention_all into v_mention from private.discord_config;
  v_desc := left(coalesce(nullif(btrim(c.objective), ''), nullif(btrim(c.description), ''), 'Campaign baru di TAPP.'), 300);
  v_fields := case when c.content_type = 'challenge'
    then jsonb_build_array(jsonb_build_object('name', 'Total hadiah', 'value', public.format_idr(c.budget), 'inline', true))
    else jsonb_build_array(jsonb_build_object('name', 'Tarif', 'value', public.format_idr(c.cpm) || ' / 1.000 views', 'inline', true)) end
    || jsonb_build_array(jsonb_build_object('name', 'Platform', 'value', coalesce(v_plat, '-'), 'inline', true))
    || case when c.min_views_to_qualify > 0 then jsonb_build_array(jsonb_build_object('name', 'Min. views', 'value', to_char(c.min_views_to_qualify, 'FM999G999G999'), 'inline', true)) else '[]'::jsonb end
    || case when c.max_earning_per_submission is not null and c.content_type <> 'challenge'
            then jsonb_build_array(jsonb_build_object('name', 'Maks. per klip', 'value', public.format_idr(c.max_earning_per_submission), 'inline', true)) else '[]'::jsonb end
    || case when c.ends_at is not null then jsonb_build_array(jsonb_build_object('name', 'Berakhir', 'value', '<t:' || extract(epoch from c.ends_at)::bigint || ':D>', 'inline', true)) else '[]'::jsonb end;
  return jsonb_build_object(
    'username', 'TAPP',
    'content', case when coalesce(v_mention, false) then '@everyone Campaign baru dibuka!' else 'Campaign baru dibuka!' end,
    'allowed_mentions', jsonb_build_object('parse', case when coalesce(v_mention, false) then '["everyone"]'::jsonb else '[]'::jsonb end),
    'embeds', jsonb_build_array(jsonb_strip_nulls(jsonb_build_object(
      'title', left(c.title, 240),
      'url', v_app || '/campaign/' || c.id,
      'description', v_desc || E'\n\n**Ambil campaign:** ' || v_app || '/campaign/' || c.id,
      'color', case when c.content_type = 'challenge' then 16096837 else 812484 end,   -- orange for challenges, TAPP blue otherwise
      'fields', v_fields,
      'image', case when c.banner_url ~ '^https://' then jsonb_build_object('url', c.banner_url) end,
      'footer', jsonb_build_object('text', 'TAPP · Bayaran dari views yang lolos verifikasi')))));
end $$;
revoke execute on function private.discord_campaign_payload(public.campaigns) from public, anon, authenticated;

-- Post a payload to the webhook (async through pg_net). Returns the request id, or null when Discord isn't set up.
create or replace function private.discord_post(p_payload jsonb) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_id bigint;
begin
  select * into cfg from private.discord_config;
  if cfg.webhook_url is null or not cfg.enabled then return null; end if;
  if to_regproc('net.http_post') is null then v_id := 0;   -- no pg_net (local tests): treat as sent
  else
    execute 'select net.http_post(url := $1, body := $2, headers := $3, timeout_milliseconds := 8000)'
      into v_id using cfg.webhook_url, p_payload, '{"Content-Type": "application/json"}'::jsonb;
  end if;
  update private.discord_config set last_request = v_id, last_sent_at = now();
  return v_id;
end $$;
revoke execute on function private.discord_post(jsonb) from public, anon, authenticated;

-- Automatic: once per campaign, when it first becomes active (created active, or activated later).
create or replace function private.discord_on_campaign_active() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
begin
  if new.status = 'active' and new.discord_posted_at is null and (tg_op = 'INSERT' or old.status is distinct from 'active') then
    if private.discord_post(private.discord_campaign_payload(new)) is not null then
      update public.campaigns set discord_posted_at = now() where id = new.id;
    end if;
  end if;
  return null;
end $$;
drop trigger if exists campaigns_discord on public.campaigns;
create trigger campaigns_discord after insert or update of status on public.campaigns
  for each row execute function private.discord_on_campaign_active();

-- ─────────────────────────────── admin ───────────────────────────────
create or replace function public.admin_discord_status() returns jsonb
language plpgsql volatile security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_code int; v_err text;
begin
  perform public.assert_admin();
  select * into cfg from private.discord_config;
  if to_regclass('net._http_response') is not null and cfg.last_request is not null then
    execute 'select status_code, error_msg from net._http_response where id = $1' into v_code, v_err using cfg.last_request;
  end if;
  return jsonb_build_object(
    'connected', cfg.webhook_url is not null, 'enabled', cfg.enabled, 'mention_all', cfg.mention_all,
    'webhook_hint', case when cfg.webhook_url is not null then '…' || right(cfg.webhook_url, 6) end,
    'last_sent_at', cfg.last_sent_at, 'last_status', v_code, 'last_error', v_err,
    'campaigns', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'posted_at', c.discord_posted_at) order by c.created_at desc)
                           from public.campaigns c where c.status = 'active'), '[]'::jsonb));
end $$;

-- p_url: null keeps the current webhook, '' removes it.
create or replace function public.admin_set_discord(p_url text, p_enabled boolean, p_mention_all boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); v_url text := btrim(p_url);
begin
  if v_url is not null and v_url <> '' and v_url !~ '^https://(discord\.com|discordapp\.com|canary\.discord\.com|ptb\.discord\.com)/api/webhooks/[0-9]+/[A-Za-z0-9_-]+$' then
    raise exception 'discord_webhook_invalid';
  end if;
  update private.discord_config set
    webhook_url = case when v_url is null then webhook_url when v_url = '' then null else v_url end,
    enabled = coalesce(p_enabled, enabled), mention_all = coalesce(p_mention_all, mention_all), updated_at = now();
  perform public.write_audit('settings.discord', 'app_setting', null, null,
    jsonb_build_object('webhook_changed', v_url is not null, 'enabled', p_enabled, 'mention_all', p_mention_all));
  return public.admin_discord_status();
end $$;

create or replace function public.admin_discord_test() returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare v_id bigint;
begin
  perform public.assert_admin();
  v_id := private.discord_post(jsonb_build_object('username', 'TAPP', 'allowed_mentions', jsonb_build_object('parse', '[]'::jsonb),
    'content', '✅ Tes dari TAPP: channel ini akan menerima pengumuman campaign baru.'));
  if v_id is null then raise exception 'discord_not_connected'; end if;
  return v_id;
end $$;

create or replace function public.admin_discord_post_campaign(p_campaign_id uuid) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare c public.campaigns; v_id bigint;
begin
  perform public.assert_admin();
  select * into c from public.campaigns where id = p_campaign_id;
  if not found then raise exception 'campaign_not_found'; end if;
  if c.status not in ('active', 'ending') then raise exception 'campaign_not_active'; end if;
  v_id := private.discord_post(private.discord_campaign_payload(c));
  if v_id is null then raise exception 'discord_not_connected'; end if;
  update public.campaigns set discord_posted_at = now() where id = c.id;
  perform public.write_audit('campaign.discord_post', 'campaign', c.id, null, null);
  return v_id;
end $$;
revoke execute on function public.admin_discord_status(), public.admin_set_discord(text, boolean, boolean), public.admin_discord_test(),
  public.admin_discord_post_campaign(uuid) from public, anon;
grant execute on function public.admin_discord_status(), public.admin_set_discord(text, boolean, boolean), public.admin_discord_test(),
  public.admin_discord_post_campaign(uuid) to authenticated;
