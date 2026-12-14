-- 0096: "Founding Clipper" badge. Granted by an admin; shown next to the creator's handle and
-- their clips go to the top of the admin review queue and the brand's submission list.
alter table public.profiles add column if not exists founding_clipper_at timestamptz;
comment on column public.profiles.founding_clipper_at is 'Set when an admin grants the Founding Clipper badge; null = no badge. Not user-updatable (column grants).';

create or replace function public.admin_set_founding_clipper(p_user_id uuid, p_on boolean)
returns void
language plpgsql security definer set search_path = public, extensions
as $$
declare v_admin uuid := public.assert_admin(); v_old timestamptz;
begin
  select founding_clipper_at into v_old from public.profiles where id = p_user_id for update;
  if not found then raise exception 'creator_not_found'; end if;
  update public.profiles set founding_clipper_at = case when p_on then coalesce(v_old, now()) else null end where id = p_user_id;
  perform public.write_audit(case when p_on then 'creator.founding_grant' else 'creator.founding_revoke' end, 'profile', p_user_id,
    jsonb_build_object('founding_clipper_at', v_old), jsonb_build_object('on', p_on));
end $$;
revoke all on function public.admin_set_founding_clipper(uuid, boolean) from public, anon;
grant execute on function public.admin_set_founding_clipper(uuid, boolean) to authenticated;

-- Admin queue: expose the flag (new column appended at the end).
create or replace view public.admin_submissions with (security_invoker = false) as
 select s.id, s.campaign_id, s.creator_id, s.platform, s.post_url, s.normalized_url, s.published_at, s.caption, s.screenshot_path, s.status,
    s.review_reason, s.reviewed_at, s.content_state, s.qualified_views, s.earned, s.last_metrics_at, s.created_at,
    c.title as campaign_title, c.status as campaign_status, c.cpm, c.min_views_to_qualify, c.max_earning_per_submission, c.budget,
    c.earned as campaign_earned, c.budget_override, c.submission_deadline,
    b.name as brand_name, p.full_name as creator_name, p.username as creator_username, p.avatar_url as creator_avatar,
    cp.status as creator_status, cp.tier as creator_tier,
    (select x.handle from creator_platforms x where x.creator_id = s.creator_id and x.platform = s.platform order by x.created_at limit 1) as account_handle,
    (select x.followers from creator_platforms x where x.creator_id = s.creator_id and x.platform = s.platform order by x.created_at limit 1) as account_followers,
    (select count(*) from submissions h where h.creator_id = s.creator_id and h.status = any (array['approved'::submission_status, 'tracking'::submission_status, 'completed'::submission_status])) as creator_approved,
    (select count(*) from submissions h where h.creator_id = s.creator_id and h.status = 'rejected'::submission_status) as creator_rejected,
    lm.id as latest_metric_id, lm.views, lm.likes, lm.comments, lm.shares, lm.saves, lm.captured_at as metrics_captured_at,
    (select count(*) from content_metrics m where m.submission_id = s.id) as metric_count,
    s.auto_hold_reason, s.auto_hold_at,
    coalesce((select pr.creator_share_pct from campaign_pricing pr where pr.campaign_id = c.id), 100::numeric) as creator_share_pct,
    (p.founding_clipper_at is not null) as creator_founding
   from submissions s
     join campaigns c on c.id = s.campaign_id
     left join brands b on b.id = c.brand_id
     left join profiles p on p.id = s.creator_id
     left join creator_profiles cp on cp.user_id = s.creator_id
     left join lateral (select content_metrics.id, content_metrics.views, content_metrics.likes, content_metrics.comments, content_metrics.shares,
            content_metrics.saves, content_metrics.captured_at
           from content_metrics where content_metrics.submission_id = s.id
          order by content_metrics.captured_at desc, content_metrics.created_at desc limit 1) lm on true
  where is_admin();

-- Creator's own cards: show the badge on their clips.
create or replace view public.my_submissions with (security_invoker = true) as
 select s.id, s.campaign_id, c.title as campaign_title, b.name as brand_name, c.status as campaign_status, s.platform, s.post_url,
    s.published_at, s.caption, s.screenshot_path, s.status, s.review_reason, s.reviewed_at, s.content_state, s.qualified_views,
    s.earned, s.last_metrics_at, s.created_at, s.updated_at, lm.views as raw_views, lm.likes, lm.comments, lm.shares, lm.saves,
    s.thumb_url, b.logo_url as brand_logo_url, sc.author as post_author, sc.views as check_views, c.min_views_to_qualify, c.cpm,
    c.max_earning_per_submission, s.auto_hold_reason, p.avatar_url as creator_avatar_url,
    (p.founding_clipper_at is not null) as creator_founding
   from submissions s
     join campaigns c on c.id = s.campaign_id
     left join brands b on b.id = c.brand_id
     left join submission_checks sc on sc.submission_id = s.id
     left join profiles p on p.id = s.creator_id
     left join lateral (select content_metrics.views, content_metrics.likes, content_metrics.comments, content_metrics.shares, content_metrics.saves
           from content_metrics where content_metrics.submission_id = s.id
          order by content_metrics.captured_at desc limit 1) lm on true
  where s.creator_id = auth.uid();
grant select on public.my_submissions to authenticated;

-- Brand list: Founding Clippers first, then newest. Return type changes, so drop and recreate.
drop function if exists public.brand_submissions(uuid);
create function public.brand_submissions(p_campaign_id uuid)
 returns table(submission_id uuid, creator_username text, platform platform, post_url text, status submission_status, published_at timestamptz,
   raw_views bigint, qualified_views bigint, spend bigint, pending_views bigint, last_metrics_at timestamptz, creator_founding boolean)
 language plpgsql stable security definer set search_path to 'public', 'extensions'
as $function$
declare v_share numeric;
begin
  if p_campaign_id not in (select private.my_brand_campaign_ids()) then raise exception 'forbidden'; end if;
  select private.spend_share(creator_share_pct, budget_fee_pct) into v_share from public.campaign_pricing where campaign_id = p_campaign_id;
  return query
  select s.id, p.username::text, s.platform, s.post_url, s.status, s.published_at, cv.raw, s.qualified_views,
    private.brand_amount(s.earned, v_share), cv.pending, cv.last_metrics_at, (p.founding_clipper_at is not null)
  from public.submissions s
  join private.clip_views(p_campaign_id) cv on cv.submission_id = s.id
  left join public.profiles p on p.id = s.creator_id
  order by (p.founding_clipper_at is not null) desc, s.created_at desc
  limit 1000;
end $function$;
revoke all on function public.brand_submissions(uuid) from public, anon;
grant execute on function public.brand_submissions(uuid) to authenticated;
