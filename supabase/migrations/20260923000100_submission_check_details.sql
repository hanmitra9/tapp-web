-- 0100: more of what the submission check reads from the public post page, for review.
-- details (jsonb, written by the submission-check Edge Function only):
--   caption, hashtags[], duration_s, saves, music, music_original, author_name, author_followers,
--   author_videos, author_likes, author_verified, region, is_ad, title (YouTube), subscribers (YouTube text)
-- Every key is optional: a platform that doesn't expose a value simply leaves it out.
alter table public.submission_checks add column if not exists details jsonb;
alter table public.submission_check_log add column if not exists saves bigint check (saves >= 0);
