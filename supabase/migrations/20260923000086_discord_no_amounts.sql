-- TAPP · 0086 · Discord campaign post shows no money amounts besides the rate.
-- The per-clip cap is shown in views (cap / rate × 1.000), and a challenge says "hadiah untuk top 10" without the pool.
-- Messages already posted are re-synced so they match.

set search_path = public, extensions;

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
         then '**Hadiah:** untuk top 10' || E'\n'
         else '**Tarif:** ' || replace(public.format_idr(c.cpm), 'Rp', 'Rp ') || ' / 1k views' || E'\n' end
    || case when c.min_views_to_qualify > 0 then '**Min Views:** ' || to_char(c.min_views_to_qualify, 'FM999G999G999') || ' views untuk cair' || E'\n' else '' end
    || case when c.max_earning_per_submission is not null and c.cpm > 0 and c.content_type <> 'challenge'
         then '**Maks per klip:** ' || to_char(round(c.max_earning_per_submission * 1000.0 / c.cpm), 'FM999G999G999') || ' views' || E'\n' else '' end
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

-- re-sync every message already in the channel
do $$ declare r record; begin
  if to_regproc('private.discord_dispatch') is null then return; end if;
  for r in select id from public.campaigns where discord_message_id is not null loop
    perform private.discord_dispatch(r.id, 'sync');
  end loop;
end $$;
