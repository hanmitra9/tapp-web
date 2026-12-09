-- TAPP · 0081 · Discord campaign post, clearer format.
-- Same layout creators know from other clipping servers: brand + title, a "Detail Campaign" block (category, type,
-- platforms), a "Pembayaran" block (rate or prize, min views, per-clip cap, budget left), the banner, the brand logo
-- as thumbnail, and a "Lihat Campaign" link button (webhooks send link buttons with ?with_components=true).

set search_path = public, extensions;

create or replace function private.discord_category_label(p text) returns text
language sql immutable as $$
  select coalesce((jsonb_build_object(
    'entertainment', 'Entertainment', 'brand', 'Brand', 'music', 'Musik', 'podcast', 'Podcast', 'gaming', 'Gaming', 'sports', 'Olahraga',
    'lifestyle', 'Lifestyle', 'education', 'Edukasi', 'other', 'Lainnya', 'finance', 'Keuangan', 'crypto', 'Kripto', 'business', 'Bisnis',
    'tech', 'Teknologi', 'self_improvement', 'Pengembangan diri', 'comedy', 'Komedi', 'food', 'Kuliner', 'travel', 'Travel',
    'fashion', 'Fashion', 'beauty', 'Kecantikan', 'health', 'Kesehatan & fitness', 'automotive', 'Otomotif', 'parenting', 'Parenting', 'news', 'Berita'
  ) ->> p), initcap(replace(p, '_', ' ')))
$$;

create or replace function private.discord_campaign_payload(c public.campaigns) returns jsonb
language plpgsql stable security definer set search_path = public, extensions as $$
declare
  v_app text := coalesce(nullif(rtrim((select value #>> '{}' from public.app_settings where key = 'app_url'), '/'), ''), 'https://tappcreators.com');
  v_link text := v_app || '/campaign/' || c.id;
  b public.brands; v_plat text; v_mention boolean; v_left int; v_dot text; v_pay text; v_detail text; v_about text;
begin
  select * into b from public.brands where id = c.brand_id;
  select string_agg(case k.platform::text when 'tiktok' then 'TikTok' when 'instagram' then 'Instagram' when 'youtube' then 'YouTube' else initcap(k.platform::text) end, ', '
                    order by case k.platform::text when 'tiktok' then 1 when 'instagram' then 2 when 'youtube' then 3 else 4 end)
    into v_plat from public.campaign_platforms k where k.campaign_id = c.id;
  select mention_all into v_mention from private.discord_config;
  v_left := private.budget_left_pct(c.budget, c.earned);
  v_dot := case when v_left >= 50 then '🟢' when v_left >= 20 then '🟡' else '🔴' end;

  v_detail := '📋 **Detail Campaign**' || E'\n'
    || '**Kategori:** ' || private.discord_category_label(c.category) || E'\n'
    || '**Tipe:** ' || case c.content_type when 'ugc' then 'UGC' when 'challenge' then 'Challenge' else 'Clipping' end || E'\n'
    || '**Platform:** ' || coalesce(v_plat, '-');
  v_pay := '💰 **Pembayaran**' || E'\n'
    || case when c.content_type = 'challenge'
         then '**Total hadiah:** ' || public.format_idr(c.budget) || ' (top 10)' || E'\n'
         else '**Tarif:** ' || replace(public.format_idr(c.cpm), 'Rp', 'Rp ') || ' / 1k views' || E'\n' end
    || case when c.min_views_to_qualify > 0 then '**Min Views:** ' || to_char(c.min_views_to_qualify, 'FM999G999G999') || ' views untuk cair' || E'\n' else '' end
    || case when c.max_earning_per_submission is not null and c.content_type <> 'challenge'
         then '**Maks per klip:** ' || public.format_idr(c.max_earning_per_submission) || E'\n' else '' end
    || case when c.ends_at is not null then '**Berakhir:** <t:' || extract(epoch from c.ends_at)::bigint || ':D>' || E'\n' else '' end
    || '**Budget:** ' || v_dot || ' ' || v_left || '% tersisa';
  v_about := nullif(left(btrim(coalesce(c.objective, '')), 200), '');

  return jsonb_build_object(
    'username', 'TAPP',
    'content', case when coalesce(v_mention, false) then '@everyone 📢 Campaign baru dibuka!' else '📢 Campaign baru dibuka!' end,
    'allowed_mentions', jsonb_build_object('parse', case when coalesce(v_mention, false) then '["everyone"]'::jsonb else '[]'::jsonb end),
    'embeds', jsonb_build_array(jsonb_strip_nulls(jsonb_build_object(
      'author', jsonb_build_object('name', coalesce(b.name, 'TAPP')),
      'title', left(c.title, 240),
      'url', v_link,
      'description', coalesce(v_about || E'\n\n', '') || v_detail || E'\n\n' || v_pay,
      'color', 16089129,                                                  -- orange accent
      'thumbnail', jsonb_build_object('url', case when b.logo_url ~ '^https://' then b.logo_url else v_app || '/assets/icons/apple-touch-icon.png' end),
      'image', case when c.banner_url ~ '^https://' then jsonb_build_object('url', c.banner_url) end,
      'footer', jsonb_build_object('text', 'TAPP · Dibayar dari views yang lolos verifikasi')))),
    'components', jsonb_build_array(jsonb_build_object('type', 1, 'components', jsonb_build_array(
      jsonb_build_object('type', 2, 'style', 5, 'label', 'Lihat Campaign', 'url', v_link)))));
end $$;
revoke execute on function private.discord_campaign_payload(public.campaigns) from public, anon, authenticated;

-- Link buttons need ?with_components=true on the webhook call.
create or replace function private.discord_post(p_payload jsonb) returns bigint
language plpgsql security definer set search_path = public, extensions as $$
declare cfg private.discord_config; v_id bigint;
begin
  select * into cfg from private.discord_config;
  if cfg.webhook_url is null or not cfg.enabled then return null; end if;
  if to_regproc('net.http_post') is null then v_id := 0;   -- no pg_net (local tests): treat as sent
  else
    execute 'select net.http_post(url := $1, body := $2, headers := $3, timeout_milliseconds := 8000)'
      into v_id using cfg.webhook_url || case when p_payload ? 'components' then '?with_components=true' else '' end,
                      p_payload, '{"Content-Type": "application/json"}'::jsonb;
  end if;
  update private.discord_config set last_request = v_id, last_sent_at = now();
  return v_id;
end $$;
revoke execute on function private.discord_post(jsonb) from public, anon, authenticated;
