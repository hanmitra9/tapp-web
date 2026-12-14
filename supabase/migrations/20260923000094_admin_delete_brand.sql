-- 0094: admin can delete a brand outright (not only suspend it), while it has no campaigns and no money on record.
-- Brand members and pending invites go with it (on delete cascade).
create or replace function public.admin_delete_brand(p_brand_id uuid)
returns void
language plpgsql security definer set search_path = public, extensions
as $$
declare v_admin uuid := public.assert_admin(); b public.brands;
begin
  select * into b from public.brands where id = p_brand_id for update;
  if not found then raise exception 'brand_not_found'; end if;
  if exists (select 1 from public.campaigns where brand_id = b.id) then raise exception 'brand_has_campaigns'; end if;
  if exists (select 1 from public.brand_ledger where brand_id = b.id)
     or exists (select 1 from public.brand_subscriptions where brand_id = b.id) then raise exception 'brand_has_billing'; end if;
  perform public.write_audit('brand.delete', 'brand', b.id, to_jsonb(b), null);
  delete from public.brands where id = b.id;
end $$;
revoke all on function public.admin_delete_brand(uuid) from public, anon;
grant execute on function public.admin_delete_brand(uuid) to authenticated;
