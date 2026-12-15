-- TAPP · 0097 · A clip must come from the creator's own verified account.
--   • The creator needs a verified account (bio code checked) on the clip's platform; linked-but-unverified no longer counts.
--   • TikTok links carry the poster's handle (tiktok.com/@handle/video/…): it must match one of the creator's verified
--     TikTok handles, so a clip from someone else's account is refused at submit instead of reaching the review queue.
--   Instagram / YouTube links don't carry the handle; the app and the submission check still compare the post's author.

set search_path = public, extensions;

create or replace function public.check_submission(p_campaign_id uuid, p_creator uuid, p_platform platform, p_post_url text, p_published_at timestamp with time zone, p_screenshot_path text)
 returns text
 language plpgsql
 stable security definer
 set search_path to 'public', 'extensions'
as $function$
declare c public.campaigns; m public.campaign_creators; v_norm text := public.normalize_post_url(p_post_url); v_detected public.platform;
        v_handle text;
begin
  select * into c from public.campaigns where id = p_campaign_id;
  if not found then raise exception 'campaign_not_found'; end if;
  select * into m from public.campaign_creators where campaign_id = c.id and creator_id = p_creator;
  if not found or m.status <> 'joined' then raise exception 'not_a_member'; end if;
  if c.status <> 'active' then raise exception 'campaign_not_accepting'; end if;
  if c.submission_deadline is not null and c.submission_deadline < now() then raise exception 'submission_deadline_passed'; end if;
  if not c.budget_override and c.earned >= c.budget then raise exception 'campaign_budget_exhausted'; end if;

  if v_norm is null then raise exception 'invalid_url'; end if;
  if v_norm ~ '^(vm|vt)\.tiktok\.com/' then raise exception 'short_link_not_allowed'; end if;
  if not exists (select 1 from public.campaign_platforms where campaign_id = c.id and platform = p_platform) then
    raise exception 'platform_not_allowed';
  end if;
  v_detected := public.platform_for_host(v_norm);
  if p_platform <> 'other' and v_detected is distinct from p_platform then raise exception 'url_platform_mismatch'; end if;
  if not exists (select 1 from public.creator_platforms where creator_id = p_creator and platform = p_platform) then
    raise exception 'platform_account_not_linked';
  end if;
  if not exists (select 1 from public.creator_platforms where creator_id = p_creator and platform = p_platform and verified_at is not null) then
    raise exception 'platform_account_not_verified';
  end if;
  if p_platform = 'tiktok' then
    v_handle := lower(substring(v_norm from '^tiktok\.com/@([^/?#]+)'));
    if v_handle is not null and not exists (
      select 1 from public.creator_platforms
      where creator_id = p_creator and platform = 'tiktok' and verified_at is not null and lower(ltrim(handle, '@')) = v_handle
    ) then
      raise exception 'post_account_mismatch';
    end if;
  end if;

  if p_published_at is null or p_published_at > now() + interval '5 minutes' then raise exception 'invalid_published_at'; end if;
  if p_published_at < m.joined_at - make_interval(mins => public.setting_int('publish_grace_minutes')::int)
     or (c.starts_at is not null and p_published_at < c.starts_at) then
    raise exception 'published_before_join';
  end if;
  if p_screenshot_path is not null and split_part(p_screenshot_path, '/', 1) <> p_creator::text then
    raise exception 'invalid_screenshot_path';
  end if;
  return v_norm;
end $function$;
