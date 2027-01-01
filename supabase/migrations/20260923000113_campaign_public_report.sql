-- 0113: public campaign report behind an unguessable link (tappcreators.com/report?t=...), no login.
-- The brand's own view: CPM, budget, spend, remaining, views, clips, creators, platforms, daily growth,
-- top clips. Admin creates or rotates the link with admin_campaign_report_token.

alter table public.campaigns add column if not exists report_token text unique;

create or replace function public.admin_campaign_report_token(p_campaign_id uuid, p_rotate boolean default false)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare v_token text;
begin
  perform public.assert_admin();
  select report_token into v_token from public.campaigns where id = p_campaign_id;
  if not found then raise exception 'campaign_not_found'; end if;
  if v_token is null or p_rotate then
    v_token := encode(extensions.gen_random_bytes(16), 'hex');
    update public.campaigns set report_token = v_token where id = p_campaign_id;
  end if;
  return v_token;
end $$;

create or replace function public.campaign_report(p_token text)
returns jsonb language plpgsql stable security definer set search_path = public, extensions as $$
declare c public.campaigns; b public.brands; v jsonb;
begin
  if p_token is null or length(p_token) < 24 then raise exception 'not_found'; end if;
  select * into c from public.campaigns where report_token = p_token;
  if not found then raise exception 'not_found'; end if;
  select * into b from public.brands where id = c.brand_id;
  with subs as (
    select s.*, coalesce(lm.views, 0)::bigint as raw_views
    from public.submissions s
    left join lateral (select views from public.content_metrics m where m.submission_id = s.id order by captured_at desc limit 1) lm on true
    where s.campaign_id = c.id and s.status in ('approved','tracking','completed')
  )
  select jsonb_build_object(
    'title', c.title, 'status', c.status, 'brand', b.name, 'brand_logo', b.logo_url, 'banner', c.banner_url,
    'started_at', coalesce(c.approved_at, c.starts_at, c.created_at), 'ends_at', c.ends_at, 'hashtag', c.hashtag,
    'platforms', coalesce((select jsonb_agg(k.platform order by k.platform) from public.campaign_platforms k where k.campaign_id = c.id), '[]'),
    'cpm', c.cpm, 'budget', c.budget, 'spent', c.earned, 'remaining', greatest(c.budget - c.earned, 0),
    'min_views', c.min_views_to_qualify, 'max_per_clip', c.max_earning_per_submission,
    'budget_used_pct', case when c.budget > 0 then least(100, round(100.0 * c.earned / c.budget))::int else 0 end,
    'creators_joined', (select count(*) from public.campaign_creators m where m.campaign_id = c.id and m.status = 'joined'),
    'creators_posted', (select count(distinct creator_id) from subs),
    'clips', (select count(*) from subs),
    'qualified_views', (select coalesce(sum(qualified_views), 0) from subs),
    'raw_views', (select coalesce(sum(raw_views), 0) from subs),
    'by_platform', coalesce((select jsonb_agg(x order by x.qualified_views desc) from (
        select platform, count(*) as clips, coalesce(sum(qualified_views), 0) as qualified_views, coalesce(sum(raw_views), 0) as raw_views, coalesce(sum(earned), 0) as spent
        from subs group by platform) x), '[]'),
    'daily', coalesce((select jsonb_agg(jsonb_build_object('day', d.d, 'views', coalesce(a.q, 0), 'spend', coalesce(a.a, 0)) order by d.d) from (
        select generate_series(greatest((coalesce(c.approved_at, c.created_at) at time zone 'Asia/Jakarta')::date, (now() at time zone 'Asia/Jakarta')::date - 29),
                               (now() at time zone 'Asia/Jakarta')::date, interval '1 day')::date as d) d
        left join (select (e.created_at at time zone 'Asia/Jakarta')::date as d, sum(e.qualified_views_delta)::bigint as q, sum(e.amount)::bigint as a
                   from public.earnings e where e.campaign_id = c.id group by 1) a on a.d = d.d), '[]'),
    'hashtag_stats', coalesce((select jsonb_agg(h order by h.platform) from (
        select distinct on (platform) platform, video_count, view_count, captured_at
        from public.campaign_hashtag_stats where campaign_id = c.id order by platform, captured_at desc) h), '[]'),
    'top_clips', coalesce((select jsonb_agg(t) from (
        select p.username as creator, s.platform, s.post_url, s.published_at, s.raw_views, s.qualified_views, s.earned as spend
        from subs s left join public.profiles p on p.id = s.creator_id
        order by s.qualified_views desc, s.raw_views desc limit 20) t), '[]'),
    'updated_at', now()
  ) into v;
  return v;
end $$;

revoke all on function public.campaign_report(text) from public;
grant execute on function public.campaign_report(text) to anon, authenticated;
revoke all on function public.admin_campaign_report_token(uuid, boolean) from public, anon;
grant execute on function public.admin_campaign_report_token(uuid, boolean) to authenticated;
