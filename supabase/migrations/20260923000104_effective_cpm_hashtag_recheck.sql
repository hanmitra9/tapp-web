-- 0104
-- 1) Effective CPM = what the brand spent per 1,000 views the campaign hashtag got on the platforms
--    (every video under the hashtag, paid or not), never less than the submitted clips' own views.
--    Hashtag reach is always >= paid views, so the effective CPM is always <= the agreed CPM.
-- 2) The views re-check skipped paid ('completed') clips, so their views never grew and "Views naik" stayed empty.

create or replace function private.campaign_hashtag_views(p_campaign_id uuid) returns bigint
language sql stable security definer set search_path = public, extensions as $$
  select coalesce(sum(t.view_count), 0)::bigint from (
    select distinct on (h.platform) h.view_count from public.campaign_hashtag_stats h
    where h.campaign_id = p_campaign_id and h.view_count is not null order by h.platform, h.captured_at desc
  ) t
$$;
grant execute on function private.campaign_hashtag_views(uuid) to authenticated;

create or replace function public.brand_campaigns()
returns table (
  id uuid, brand_id uuid, brand_name text, title text, category text, status public.campaign_status,
  cpm bigint, budget bigint, spent bigint, remaining bigint, starts_at timestamptz, ends_at timestamptz,
  submission_deadline timestamptz, platforms text[], creators_joined bigint, submissions bigint, approved bigint,
  qualified_views bigint, raw_views bigint,
  pending_views bigint, excluded_views bigint, fee_pct numeric, platform_fee bigint, total_cost bigint, effective_cpm bigint,
  last_metrics_at timestamptz, last_qualified_at timestamptz
)
language sql stable security definer set search_path = public, extensions as $$
  select c.id, c.brand_id, b.name, c.title, c.category, c.status, pr.brand_cpm, pr.brand_budget, x.spent,
    greatest(pr.brand_budget - x.spent, 0), c.starts_at, c.ends_at, c.submission_deadline,
    array(select k.platform::text from public.campaign_platforms k where k.campaign_id = c.id order by 1),
    (select count(*) from public.campaign_creators m where m.campaign_id = c.id and m.status = 'joined'),
    (select count(*) from public.submissions s where s.campaign_id = c.id),
    (select count(*) from public.submissions s where s.campaign_id = c.id and s.status in ('approved','tracking','completed')),
    v.qualified, v.raw, v.pending, greatest(v.raw - v.qualified - v.pending, 0),
    public.platform_fee_pct(), round(x.spent * public.platform_fee_pct() / 100)::bigint,
    (x.spent + round(x.spent * public.platform_fee_pct() / 100))::bigint,
    case when greatest(h.views, v.raw) > 0 then round(x.spent * 1000.0 / greatest(h.views, v.raw))::bigint end,
    v.last_metrics_at, v.last_qualified_at
  from public.campaigns c join public.brands b on b.id = c.brand_id
  join public.campaign_pricing pr on pr.campaign_id = c.id
  cross join lateral (select private.brand_amount(c.earned, private.spend_share(pr.creator_share_pct, pr.budget_fee_pct)) as spent) x
  cross join lateral (
    select coalesce(sum(cv.qualified), 0)::bigint as qualified, coalesce(sum(cv.raw), 0)::bigint as raw, coalesce(sum(cv.pending), 0)::bigint as pending,
           max(cv.last_metrics_at) as last_metrics_at, max(cv.last_qualified_at) as last_qualified_at
    from private.clip_views(c.id) cv
  ) v
  cross join lateral (select private.campaign_hashtag_views(c.id) as views) h
  where c.id in (select private.my_brand_campaign_ids()) and c.status <> 'draft'
  order by case c.status when 'active' then 0 when 'ending' then 1 when 'paused' then 2 else 3 end, c.created_at desc
$$;

create or replace function public.due_submission_checks(p_limit integer default 25)
returns setof uuid language sql stable security definer set search_path = public, extensions as $$
  select s.id from public.submissions s
  left join public.submission_checks c on c.submission_id = s.id
  where s.status in ('pending_review', 'approved', 'tracking', 'flagged', 'completed')
    and s.created_at > now() - interval '30 days'
    and (c.checked_at is null or c.checked_at < now() - interval '6 hours')
  order by c.checked_at nulls first
  limit greatest(1, least(p_limit, 50))
$$;
