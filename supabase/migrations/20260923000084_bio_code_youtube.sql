-- TAPP · 0084 · Bio code also for YouTube (code goes in the channel description).
-- The bio-check Edge Function now reads TikTok through its embed page when the profile page is a bot challenge, and
-- reads a YouTube channel's description; this lets YouTube accounts get a code too.

set search_path = public, extensions;

create or replace function public.bio_code_issue(p_platform_id uuid) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare x public.creator_platforms; v_code text; v_alpha constant text := 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; i int;
begin
  if auth.uid() is null then raise exception 'not_authenticated'; end if;
  select * into x from public.creator_platforms where id = p_platform_id and creator_id = auth.uid() for update;
  if not found then raise exception 'platform_not_found'; end if;
  if x.platform not in ('tiktok', 'instagram', 'youtube') then raise exception 'bio_code_unsupported_platform'; end if;
  if x.verified_at is not null then raise exception 'already_verified'; end if;
  if x.bio_code is not null and x.bio_code_at > now() - interval '7 days' then
    return jsonb_build_object('code', x.bio_code, 'status', x.bio_status, 'handle', x.handle, 'platform', x.platform);
  end if;
  loop
    v_code := 'TAPP-';
    for i in 1..6 loop v_code := v_code || substr(v_alpha, 1 + (get_byte(gen_random_bytes(1), 0) % length(v_alpha)), 1); end loop;
    exit when not exists (select 1 from public.creator_platforms where bio_code = v_code);
  end loop;
  update public.creator_platforms set bio_code = v_code, bio_code_at = now(), bio_status = 'code_issued', bio_note = null where id = x.id;
  return jsonb_build_object('code', v_code, 'status', 'code_issued', 'handle', x.handle, 'platform', x.platform);
end $$;
revoke execute on function public.bio_code_issue(uuid) from public, anon;
grant execute on function public.bio_code_issue(uuid) to authenticated;
