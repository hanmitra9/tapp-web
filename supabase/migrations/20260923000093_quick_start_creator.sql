-- 0093: sign-up without the onboarding form. After the email is verified the creator goes straight in:
-- username made from the name/email, account active at once (no review wait). Socials are asked when joining a
-- campaign (join_campaign: platform_not_eligible), the payout method when withdrawing (request_payout: payout_method_missing).

create or replace function private.quick_start_creator(p_uid uuid)
returns public.creator_profiles
language plpgsql security definer set search_path = public, extensions
as $$
declare r public.creator_profiles; v_name text; v_email text; v_base text; v_try text; i int := 0;
begin
  select * into r from public.creator_profiles where user_id = p_uid for update;
  if not found then raise exception 'creator_profile_missing'; end if;
  if r.status in ('suspended', 'banned') then raise exception 'creator_not_eligible:%', r.status; end if;

  select p.full_name, u.email into v_name, v_email from public.profiles p join auth.users u on u.id = p.id where p.id = p_uid;
  if not exists (select 1 from public.profiles where id = p_uid and username is not null) then
    -- "Rani Putri" / rani.putri@… → rani.putri (a-z, 0-9, dot, underscore; 3–20 chars), then a number if taken.
    v_base := lower(coalesce(nullif(btrim(v_name), ''), split_part(v_email, '@', 1), 'kreator'));
    v_base := regexp_replace(translate(v_base, ' -', '..'), '[^a-z0-9._]', '', 'g');
    v_base := btrim(regexp_replace(v_base, '\.{2,}', '.', 'g'), '._');
    if char_length(v_base) < 3 then v_base := 'kreator'; end if;
    v_base := left(v_base, 20);
    v_try := v_base;
    while exists (select 1 from public.profiles where lower(username) = v_try)
      or v_try = any (array['admin', 'administrator', 'tapp', 'tappcreators', 'support', 'official', 'help', 'root', 'system', 'moderator']) loop
      i := i + 1;
      v_try := left(v_base, 20 - char_length((floor(random() * 9000) + 1000)::int::text)) || (floor(random() * 9000) + 1000)::int::text;
      if i > 20 then v_try := 'kreator' || replace(left(p_uid::text, 8), '-', ''); exit; end if;
    end loop;
    update public.profiles set username = v_try where id = p_uid;
  end if;

  update public.creator_profiles set
    onboarding_completed_at = coalesce(onboarding_completed_at, now()),
    status = case when status in ('pending', 'verified') then 'active'::public.creator_status else status end,
    status_changed_at = case when status in ('pending', 'verified') then now() else status_changed_at end
  where user_id = p_uid returning * into r;
  return r;
end $$;
revoke all on function private.quick_start_creator(uuid) from public, anon, authenticated;

create or replace function public.quick_start_creator()
returns public.creator_profiles
language plpgsql security definer set search_path = public, extensions
as $$
declare v_uid uuid := auth.uid();
begin
  if v_uid is null then raise exception 'not_authenticated'; end if;
  if not exists (select 1 from auth.users where id = v_uid and email_confirmed_at is not null) then
    raise exception 'email_not_verified';
  end if;
  if exists (select 1 from public.profiles where id = v_uid and role <> 'creator') then raise exception 'not_a_creator'; end if;
  return private.quick_start_creator(v_uid);
end $$;
revoke all on function public.quick_start_creator() from public, anon;
grant execute on function public.quick_start_creator() to authenticated;

-- Creators already waiting (unfinished form or waiting for review) go in now.
select private.quick_start_creator(cp.user_id)
from public.creator_profiles cp
join public.profiles p on p.id = cp.user_id and p.role = 'creator'
join auth.users u on u.id = cp.user_id and u.email_confirmed_at is not null
where cp.status in ('pending', 'verified');
