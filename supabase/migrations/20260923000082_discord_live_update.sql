-- TAPP · 0082 · One Discord message per campaign, kept up to date.
-- Posting and editing now go through the discord-sync Edge Function (pg_net can't send the PATCH that edits a
-- Discord message). The campaign remembers its message id; when its banner, title, rate, min views, per-clip cap,
-- end date, status or budget left changes, the same message is edited instead of posting a new one. A finished,
-- paused or cancelled campaign says so in its message. If the message was deleted in Discord, the next change posts
-- a fresh one.

set search_path = public, extensions;

alter table public.campaigns add column if not exists discord_message_id text;
insert into public.app_settings (key, value) values ('discord_sync_url', to_jsonb('https://njffqsbddzztfxxbavpp.supabase.co/functions/v1/discord-sync'::text))
on conflict (key) do nothing;

-- Ask the Edge Function to post ('post') or edit-or-post ('sync') one campaign. No-op when Discord is off.
create or replace function private.discord_dispatch(p_campaign_id uuid, p_mode text) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_url text; v_id bigint;
begin
  select * into cfg from private.discord_config;
  if cfg.webhook_url is null or not cfg.enabled then return null; end if;
  v_url := (select value #>> '{}' from public.app_settings where key = 'discord_sync_url');
  if v_url is null or to_regproc('net.http_post') is null or to_regclass('vault.decrypted_secrets') is null then return 0; end if;
  execute $q$select net.http_post(url := $1, body := $2,
      headers := jsonb_build_object('Content-Type', 'application/json',
        'x-dispatch-secret', (select decrypted_secret from vault.decrypted_secrets where name = 'fetch_metrics_secret')),
      timeout_milliseconds := 15000)$q$
    into v_id using v_url, jsonb_build_object('campaign_id', p_campaign_id, 'mode', p_mode);
  update private.discord_config set last_request = v_id, last_sent_at = now();
  return v_id;
end $$;
revoke execute on function private.discord_dispatch(uuid, text) from public, anon, authenticated;

-- For the Edge Function: where to send, which message to edit, and the message itself (status-aware).
create or replace function public.discord_sync_payload(p_campaign_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public, extensions as $$
declare c public.campaigns; cfg private.discord_config; p jsonb; v_head text;
begin
  select * into c from public.campaigns where id = p_campaign_id;
  if not found then return null; end if;
  select * into cfg from private.discord_config;
  p := private.discord_campaign_payload(c);
  v_head := case c.status
    when 'completed' then '✅ Campaign ini sudah selesai. Terima kasih untuk semua kreator!'
    when 'archived' then '✅ Campaign ini sudah selesai.'
    when 'cancelled' then '❌ Campaign ini dibatalkan.'
    when 'paused' then '⏸️ Campaign dijeda sementara.'
    when 'ending' then '⏳ Budget hampir habis, buruan submit!'
    else null end;
  if v_head is not null then
    p := p || jsonb_build_object('content', v_head, 'allowed_mentions', jsonb_build_object('parse', '[]'::jsonb));
  end if;
  if c.status in ('completed', 'archived', 'cancelled') then p := p - 'components'; end if;   -- nothing left to join
  return jsonb_build_object(
    'webhook_url', case when cfg.enabled then cfg.webhook_url end,
    'message_id', c.discord_message_id, 'status', c.status, 'payload', p);
end $$;

create or replace function public.discord_set_message(p_campaign_id uuid, p_message_id text) returns void
language sql security definer set search_path = public, extensions as $$
  update public.campaigns set discord_message_id = p_message_id, discord_posted_at = now() where id = p_campaign_id;
$$;
revoke execute on function public.discord_sync_payload(uuid), public.discord_set_message(uuid, text) from public, anon, authenticated;
grant execute on function public.discord_sync_payload(uuid), public.discord_set_message(uuid, text) to service_role;

-- First activation posts; later changes to what the message shows edit it.
drop trigger if exists campaigns_discord on public.campaigns;
drop function if exists private.discord_on_campaign_active();
create or replace function private.discord_on_campaign_change() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
begin
  if tg_op = 'INSERT' then
    if new.status = 'active' then perform private.discord_dispatch(new.id, 'sync'); end if;
    return null;
  end if;
  if new.discord_message_id is null then
    -- never posted: post when it goes active (once; the Edge Function stores the message id)
    if new.status = 'active' and old.status is distinct from 'active' and new.discord_posted_at is null then
      perform private.discord_dispatch(new.id, 'sync');
    end if;
  elsif (new.title, new.objective, new.category, new.cpm, new.banner_url, new.min_views_to_qualify, new.max_earning_per_submission,
         new.ends_at, new.status, new.content_type)
        is distinct from
        (old.title, old.objective, old.category, old.cpm, old.banner_url, old.min_views_to_qualify, old.max_earning_per_submission,
         old.ends_at, old.status, old.content_type)
     or private.budget_left_pct(new.budget, new.earned) <> private.budget_left_pct(old.budget, old.earned) then
    perform private.discord_dispatch(new.id, 'sync');
  end if;
  return null;
end $$;
create trigger campaigns_discord after insert or update on public.campaigns
  for each row execute function private.discord_on_campaign_change();

-- Platforms live in their own table: editing them updates the message too.
create or replace function private.discord_on_platform_change() returns trigger
language plpgsql security definer set search_path = public, extensions as $$
declare v_id uuid := coalesce(new.campaign_id, old.campaign_id);
begin
  if exists (select 1 from public.campaigns where id = v_id and discord_message_id is not null) then perform private.discord_dispatch(v_id, 'sync'); end if;
  return null;
end $$;
drop trigger if exists campaign_platforms_discord on public.campaign_platforms;
create trigger campaign_platforms_discord after insert or delete on public.campaign_platforms
  for each row execute function private.discord_on_platform_change();

-- Admin "Kirim ulang": always a new message (it becomes the one that gets updated).
create or replace function public.admin_discord_post_campaign(p_campaign_id uuid) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare c public.campaigns; v_id bigint;
begin
  perform public.assert_admin();
  select * into c from public.campaigns where id = p_campaign_id;
  if not found then raise exception 'campaign_not_found'; end if;
  if c.status not in ('active', 'ending') then raise exception 'campaign_not_active'; end if;
  v_id := private.discord_dispatch(c.id, 'post');
  if v_id is null then raise exception 'discord_not_connected'; end if;
  perform public.write_audit('campaign.discord_post', 'campaign', c.id, null, null);
  return v_id;
end $$;
