-- 0110: "Klip diupload" in the daily payout recap counts videos from the campaign hashtag (TikTok + YouTube),
-- like the brand panel: the rise in the hashtag's video count during the day, per campaign and platform.
-- Campaigns without hashtag readings keep counting submissions.
create or replace function private.payout_day_stats(p_day date) returns jsonb
language sql stable security definer set search_path = public as $$
  with b as (select (p_day::timestamp at time zone 'Asia/Jakarta') as t0, ((p_day + 1)::timestamp at time zone 'Asia/Jakarta') as t1),
  tagged as (select distinct h.campaign_id, h.platform from campaign_hashtag_stats h, b where h.captured_at < b.t1),
  tag_clips as (
    select t.campaign_id, sum(greatest(
      coalesce((select h.video_count from campaign_hashtag_stats h where h.campaign_id = t.campaign_id and h.platform = t.platform and h.captured_at < b.t1 order by h.captured_at desc limit 1), 0)
      - coalesce((select h.video_count from campaign_hashtag_stats h where h.campaign_id = t.campaign_id and h.platform = t.platform and h.captured_at < b.t0 order by h.captured_at desc limit 1),
                 (select h.video_count from campaign_hashtag_stats h where h.campaign_id = t.campaign_id and h.platform = t.platform and h.captured_at >= b.t0 order by h.captured_at limit 1), 0),
      0)) as n
    from tagged t, b group by t.campaign_id)
  select jsonb_build_object(
    'day', p_day,
    'views', (select coalesce(sum(greatest(ps.qualified_views - coalesce(ps.previous_qualified_views, 0), 0)), 0)
              from performance_snapshots ps, b where ps.created_at >= b.t0 and ps.created_at < b.t1),
    'clips', (select coalesce(sum(n), 0) from tag_clips)
           + (select count(*) from submissions s, b where s.created_at >= b.t0 and s.created_at < b.t1
                and s.campaign_id not in (select campaign_id from tag_clips)),
    'creators', (select count(distinct e.creator_id) from earnings e, b where e.created_at >= b.t0 and e.created_at < b.t1 and e.amount > 0),
    'earned', (select coalesce(sum(e.amount), 0) from earnings e, b where e.created_at >= b.t0 and e.created_at < b.t1 and e.amount > 0))
$$;
revoke execute on function private.payout_day_stats(date) from public, anon, authenticated;
