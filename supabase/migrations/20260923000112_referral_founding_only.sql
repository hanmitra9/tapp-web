-- 0112: "Ajak & cuan" is for Founding Clippers only, Rp50.000 per invited friend who qualifies
-- (3 accepted clips + first withdrawal paid, as in 0072).
-- Other creators' codes no longer attach a referral, and a referrer whose badge was revoked gets no new reward.
-- Bonuses already earned stay payable (withdrawals read referral_rewards as before).

update public.app_settings set value = '50000'::jsonb, updated_at = now() where key = 'referral_bonus_idr';

create or replace function public.claim_referral(p_code text) returns boolean
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid(); v_ref uuid; v_created timestamptz;
begin
  if v_uid is null then raise exception 'not_authenticated'; end if;
  if p_code is null or btrim(p_code) = '' then return false; end if;
  select id into v_ref from public.profiles where referral_code = upper(btrim(p_code)) and founding_clipper_at is not null;
  if v_ref is null or v_ref = v_uid then return false; end if;
  select created_at into v_created from public.profiles where id = v_uid;
  if v_created < now() - interval '14 days' then return false; end if;
  if exists (select 1 from public.payout_requests where creator_id = v_uid) then return false; end if;
  insert into public.referrals (referee_id, referrer_id) values (v_uid, v_ref) on conflict (referee_id) do nothing;
  if not found then return false; end if;
  perform public.notify(v_ref, 'referral', 'Teman kamu bergabung',
    'Seseorang daftar lewat link undanganmu. Bonus masuk setelah dia punya 3 klip diterima dan pencairan pertamanya dibayar.',
    jsonb_build_object('referee', v_uid));
  return true;
end $$;
revoke execute on function public.claim_referral(text) from public, anon;
grant execute on function public.claim_referral(text) to authenticated;

create or replace function private.maybe_reward_referral(p_referee uuid) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_ref uuid; v_amount bigint;
begin
  select referrer_id into v_ref from public.referrals where referee_id = p_referee;
  if v_ref is null or exists (select 1 from public.referral_rewards where referee_id = p_referee) then return; end if;
  if not exists (select 1 from public.profiles where id = v_ref and founding_clipper_at is not null) then return; end if;
  if not exists (select 1 from public.payout_requests where creator_id = p_referee and status = 'paid') then return; end if;
  if (select count(*) from public.submissions where creator_id = p_referee and status in ('approved', 'tracking', 'completed')) < 3 then return; end if;
  v_amount := private.setting_num('referral_bonus_idr', 50000)::bigint;
  if v_amount <= 0 then return; end if;
  insert into public.referral_rewards (referrer_id, referee_id, amount) values (v_ref, p_referee, v_amount) on conflict (referee_id) do nothing;
  if found then
    perform public.notify(v_ref, 'referral', 'Bonus referral masuk',
      format('Teman yang kamu undang sudah aktif dan cair pertama kali. %s ikut ditambahkan di pencairanmu berikutnya.', public.format_idr(v_amount)),
      jsonb_build_object('amount', v_amount));
  end if;
end $$;
revoke execute on function private.maybe_reward_referral(uuid) from public, anon, authenticated;

-- Non-founding creators get eligible=false (no code is made for them) plus any bonus they still have.
create or replace function public.my_referral() returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid(); v_code text; v_founding boolean;
begin
  if v_uid is null then raise exception 'not_authenticated'; end if;
  select referral_code, founding_clipper_at is not null into v_code, v_founding from public.profiles where id = v_uid for update;
  if coalesce(v_founding, false) and v_code is null then
    v_code := private.new_referral_code();
    update public.profiles set referral_code = v_code where id = v_uid;
  end if;
  return jsonb_build_object(
    'eligible', coalesce(v_founding, false),
    'code', case when v_founding then v_code end,
    'bonus', private.setting_num('referral_bonus_idr', 50000)::bigint,
    'invited', (select count(*) from public.referrals where referrer_id = v_uid),
    'rewarded', (select count(*) from public.referral_rewards where referrer_id = v_uid),
    'available', (select coalesce(sum(amount), 0) from public.referral_rewards where referrer_id = v_uid and status = 'available'),
    'earned', (select coalesce(sum(amount), 0) from public.referral_rewards where referrer_id = v_uid),
    'friends', coalesce((
      select jsonb_agg(jsonb_build_object(
        'name', coalesce(p.full_name, p.username, 'Creator'),
        'joined_at', r.created_at,
        'rewarded', exists (select 1 from public.referral_rewards w where w.referee_id = r.referee_id),
        'clips', least(3, (select count(*) from public.submissions s where s.creator_id = r.referee_id and s.status in ('approved', 'tracking', 'completed'))),
        'paid', exists (select 1 from public.payout_requests q where q.creator_id = r.referee_id and q.status = 'paid'))
        order by r.created_at desc)
      from public.referrals r join public.profiles p on p.id = r.referee_id
      where r.referrer_id = v_uid), '[]'::jsonb)
  );
end $$;
revoke execute on function public.my_referral() from public, anon;
grant execute on function public.my_referral() to authenticated;
