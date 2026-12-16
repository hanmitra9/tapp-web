-- Bonus saldo from TAPP to a creator, not tied to a clip (e.g. a goodwill/early-supporter bonus).
-- It lives in public.earnings so it shows in Saldo, counts toward the minimum payout and is withdrawn like any other
-- earning. A bonus row has no campaign/submission/snapshot (so it never touches a brand budget or campaign stats);
-- admin_finance_monthly already counts it as creator cost (left join on pricing).
alter table public.earnings add column if not exists kind text not null default 'clip';
alter table public.earnings add column if not exists note text;
alter table public.earnings drop constraint if exists earnings_kind_check;
alter table public.earnings add constraint earnings_kind_check check (kind in ('clip', 'bonus'));
alter table public.earnings alter column campaign_id drop not null, alter column submission_id drop not null, alter column snapshot_id drop not null;
alter table public.earnings drop constraint if exists earnings_clip_refs;
alter table public.earnings add constraint earnings_clip_refs
  check (kind = 'bonus' or (campaign_id is not null and submission_id is not null and snapshot_id is not null));
alter table public.earnings drop constraint if exists earnings_bonus_positive;
alter table public.earnings add constraint earnings_bonus_positive check (kind <> 'bonus' or (amount > 0 and campaign_id is null));

-- Credit a bonus right away (status available), tell the creator, audit it.
create or replace function private.grant_bonus(p_creator_id uuid, p_amount bigint, p_note text, p_admin uuid)
returns uuid language plpgsql security definer set search_path = public, extensions as $$
declare v_id uuid; v_note text := coalesce(nullif(btrim(p_note), ''), 'Bonus dari TAPP');
begin
  if p_amount is null or p_amount < 1000 or p_amount > 5000000 then raise exception 'invalid_amount'; end if;
  if not exists (select 1 from public.creator_profiles where user_id = p_creator_id) then raise exception 'creator_not_found'; end if;
  insert into public.earnings (creator_id, kind, note, qualified_views_delta, cpm, amount, status, available_at)
  values (p_creator_id, 'bonus', left(v_note, 120), 0, 0, p_amount, 'available', now())
  returning id into v_id;
  perform public.notify(p_creator_id, 'earnings_update', format('Bonus +%s masuk saldo', public.format_idr(p_amount)),
    format('%s. Bisa langsung ditarik dari menu Saldo.', v_note), jsonb_build_object('earning_id', v_id, 'amount', p_amount, 'kind', 'bonus'));
  insert into public.audit_logs (actor_id, actor_role, action, entity_type, entity_id, after)
  values (p_admin, 'admin', 'earnings.bonus', 'earning', v_id, jsonb_build_object('creator_id', p_creator_id, 'amount', p_amount, 'note', v_note));
  return v_id;
end $$;
revoke all on function private.grant_bonus(uuid, bigint, text, uuid) from public, anon, authenticated;

create or replace function public.admin_grant_bonus(p_creator_id uuid, p_amount bigint, p_note text default null)
returns uuid language plpgsql security definer set search_path = public, extensions as $$
begin
  return private.grant_bonus(p_creator_id, p_amount, p_note, public.assert_admin());
end $$;
revoke all on function public.admin_grant_bonus(uuid, bigint, text) from public, anon;
grant execute on function public.admin_grant_bonus(uuid, bigint, text) to authenticated;
