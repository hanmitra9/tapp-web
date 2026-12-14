-- 0091: video preview on the creator's submission card.
-- submission-check stores the post's thumbnail in the public clip-thumbs bucket and its URL on the submission;
-- my_submissions also returns what the card shows next to it (account seen on the post, brand logo, min views, rate, hold).

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('clip-thumbs', 'clip-thumbs', true, 1048576, array['image/jpeg', 'image/png', 'image/webp'])
on conflict (id) do nothing;

alter table public.submissions add column if not exists thumb_url text;

create or replace view public.my_submissions with (security_invoker = true) as
 select s.id,
    s.campaign_id,
    c.title as campaign_title,
    b.name as brand_name,
    c.status as campaign_status,
    s.platform,
    s.post_url,
    s.published_at,
    s.caption,
    s.screenshot_path,
    s.status,
    s.review_reason,
    s.reviewed_at,
    s.content_state,
    s.qualified_views,
    s.earned,
    s.last_metrics_at,
    s.created_at,
    s.updated_at,
    lm.views as raw_views,
    lm.likes,
    lm.comments,
    lm.shares,
    lm.saves,
    s.thumb_url,
    b.logo_url as brand_logo_url,
    sc.author as post_author,
    sc.views as check_views,
    c.min_views_to_qualify,
    c.cpm,
    c.max_earning_per_submission,
    s.auto_hold_reason
   from submissions s
     join campaigns c on c.id = s.campaign_id
     left join brands b on b.id = c.brand_id
     left join submission_checks sc on sc.submission_id = s.id
     left join lateral ( select content_metrics.views,
            content_metrics.likes,
            content_metrics.comments,
            content_metrics.shares,
            content_metrics.saves
           from content_metrics
          where content_metrics.submission_id = s.id
          order by content_metrics.captured_at desc
         limit 1) lm on true
  where s.creator_id = auth.uid();

grant select on public.my_submissions to authenticated;
