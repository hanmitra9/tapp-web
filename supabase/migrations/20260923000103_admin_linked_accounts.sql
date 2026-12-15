-- 0103: "Koneksi akun" listed only OAuth logins (creator_platform_connections), which nobody uses: creators link
-- accounts with the bio code (creator_platforms). The page now lists those, with what the bot sees for each.

create or replace function public.admin_linked_accounts(p_filter text default 'verified', p_search text default null)
returns table (id uuid, creator_id uuid, full_name text, username text, founding boolean, platform text, handle text, profile_url text,
               followers integer, verified_at timestamptz, bio_status text, bio_note text, linked_at timestamptz,
               clips bigint, clips_paid bigint, last_check_at timestamptz, other_creators bigint)
language plpgsql stable security definer set search_path = public, extensions as $$
declare v_q text := nullif(lower(btrim(p_search)), '');
begin
  perform public.assert_admin();
  return query
  select x.id, x.creator_id, p.full_name, p.username::text, p.founding_clipper_at is not null, x.platform::text, x.handle, x.profile_url,
    x.followers, x.verified_at, x.bio_status, x.bio_note, x.created_at,
    (select count(*) from public.submissions s where s.creator_id = x.creator_id and s.platform = x.platform),
    (select count(*) from public.submissions s where s.creator_id = x.creator_id and s.platform = x.platform and s.status = 'completed'),
    (select max(k.checked_at) from public.submission_checks k join public.submissions s on s.id = k.submission_id
      where s.creator_id = x.creator_id and s.platform = x.platform),
    -- the same handle linked by another creator: a shared or borrowed account
    (select count(*) from public.creator_platforms y where y.platform = x.platform and lower(y.handle) = lower(x.handle) and y.creator_id <> x.creator_id)
  from public.creator_platforms x
  join public.profiles p on p.id = x.creator_id
  where (coalesce(p_filter, 'all') = 'all'
         or (p_filter = 'verified' and x.verified_at is not null)
         or (p_filter = 'pending' and x.verified_at is null))
    and (v_q is null or lower(x.handle) like '%' || v_q || '%' or lower(coalesce(p.full_name, '')) like '%' || v_q || '%'
         or lower(coalesce(p.username::text, '')) like '%' || v_q || '%')
  order by x.verified_at desc nulls last, x.created_at desc
  limit 500;
end $$;

-- Take back a verification (account sold, shared, or not the creator's). The creator is told why and must verify again.
create or replace function public.admin_unverify_platform(p_platform_id uuid, p_reason text)
returns void language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); x public.creator_platforms;
begin
  if nullif(btrim(p_reason), '') is null then raise exception 'reason_required'; end if;
  select * into x from public.creator_platforms where id = p_platform_id for update;
  if not found then raise exception 'platform_not_found'; end if;
  update public.creator_platforms set verified_at = null, bio_status = 'rejected', bio_note = btrim(p_reason), bio_checked_at = now() where id = x.id;
  perform public.notify(x.creator_id, 'platform_rejected', 'Verifikasi akun dicabut',
    format('@%s: %s', x.handle, btrim(p_reason)), jsonb_build_object('platform', x.platform));
  perform public.write_audit('platform.unverified', 'creator_platform', x.id, jsonb_build_object('verified_at', x.verified_at),
    jsonb_build_object('reason', p_reason), '{}'::jsonb);
end $$;

revoke all on function public.admin_linked_accounts(text, text) from public, anon;
revoke all on function public.admin_unverify_platform(uuid, text) from public, anon;
grant execute on function public.admin_linked_accounts(text, text) to authenticated;
grant execute on function public.admin_unverify_platform(uuid, text) to authenticated;
