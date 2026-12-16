-- admin_topups: profiles.username is citext but the function returns text → "structure of query does not match function result type".
-- Cast it. Nothing else changes.
create or replace function public.admin_topups()
returns table (submission_id uuid, creator_id uuid, creator_username text, creator_founding boolean, campaign_id uuid, campaign_title text,
               platform text, post_url text, cpm bigint, paid_views bigint, paid_amount bigint, latest_views bigint, last_metrics_at timestamptz,
               pending_views bigint, pending_amount bigint, pending_since timestamptz, hold_reason text, held_amount bigint)
language plpgsql stable security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return query
  with pend as (
    select e.submission_id sid, sum(e.qualified_views_delta)::bigint v, sum(e.amount)::bigint a, min(e.created_at) since
    from public.earnings e where e.needs_review and e.status = 'pending' group by e.submission_id
  )
  select s.id, s.creator_id, p.username::text, p.founding_clipper_at is not null, c.id, c.title, s.platform::text, s.post_url, c.cpm,
    (s.qualified_views - coalesce(pd.v, 0))::bigint, (s.earned - coalesce(pd.a, 0))::bigint, lm.views, s.last_metrics_at,
    coalesce(pd.v, 0), coalesce(pd.a, 0), pd.since,
    case when s.auto_hold_reason is not null and lm.views > s.qualified_views then s.auto_hold_reason end,
    case when s.auto_hold_reason is not null and lm.views > s.qualified_views
      then least((greatest(lm.views - s.qualified_views, 0) * c.cpm) / 1000,
                 coalesce(c.max_earning_per_submission - s.earned, (greatest(lm.views - s.qualified_views, 0) * c.cpm) / 1000))::bigint
      else 0 end
  from public.submissions s
  join public.campaigns c on c.id = s.campaign_id
  left join public.profiles p on p.id = s.creator_id
  left join pend pd on pd.sid = s.id
  left join lateral (select x.views from public.content_metrics x where x.submission_id = s.id order by x.captured_at desc, x.created_at desc limit 1) lm on true
  where s.status = 'completed' and not s.topup_blocked
    and (pd.sid is not null or (s.auto_hold_reason is not null and lm.views > s.qualified_views))
  order by p.founding_clipper_at is not null desc, coalesce(pd.since, s.auto_hold_at);
end $$;
