-- TAPP · 0083 · Delete a campaign even with joins and submissions, as long as no money moved.
-- Before (0063) only campaigns with zero submissions could be deleted, and running ones with joined creators not at
-- all. Now the admin can delete any campaign whose clips never earned anything (no earnings rows, no withdrawals or
-- subscription tied to it): its submissions and their readings, disputes and joins go with it, joined creators are
-- told why, and its Discord message is removed. Campaigns with creator earnings keep their history: archive instead.

set search_path = public, extensions;

drop function if exists public.admin_delete_campaign(uuid);
create or replace function public.admin_delete_campaign(p_campaign_id uuid, p_reason text default null) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); c public.campaigns; v_url text; v_reason text := nullif(btrim(p_reason), '');
begin
  select * into c from public.campaigns where id = p_campaign_id for update;
  if not found then raise exception 'campaign_not_found'; end if;
  if exists (select 1 from public.earnings where campaign_id = c.id) then raise exception 'campaign_has_earnings'; end if;
  if exists (select 1 from public.payout_requests p join public.submissions s on s.id = p.submission_id where s.campaign_id = c.id) then
    raise exception 'campaign_has_earnings'; end if;
  if exists (select 1 from public.brand_subscriptions where campaign_id = c.id) then raise exception 'campaign_has_subscription'; end if;

  -- tell the creators who joined (before the joins go)
  insert into public.notifications (user_id, type, title, body, data)
  select m.creator_id, 'campaign_removed', 'Campaign dihapus',
    format('Campaign %s dihapus oleh tim TAPP%s.', c.title, coalesce(': ' || v_reason, '')), '{}'::jsonb
  from public.campaign_creators m where m.campaign_id = c.id and m.status = 'joined';

  -- Discord message (0082), best effort
  if c.discord_message_id is not null and to_regproc('net.http_delete') is not null then
    select webhook_url into v_url from private.discord_config;
    if v_url is not null then
      execute 'select net.http_delete(url := $1)' using v_url || '/messages/' || c.discord_message_id;
    end if;
  end if;

  perform public.write_audit('campaign.delete', 'campaign', c.id, to_jsonb(c), jsonb_build_object('reason', v_reason));
  delete from public.disputes where submission_id in (select id from public.submissions where campaign_id = c.id);
  delete from public.performance_snapshots where submission_id in (select id from public.submissions where campaign_id = c.id);
  -- content_metrics are append-only (0001 trigger); deleting a whole campaign's readings is the one allowed exception
  alter table public.content_metrics disable trigger content_metrics_append_only;
  delete from public.content_metrics where submission_id in (select id from public.submissions where campaign_id = c.id);
  alter table public.content_metrics enable trigger content_metrics_append_only;
  delete from public.submissions where campaign_id = c.id;
  delete from public.campaigns where id = c.id;
end $$;
revoke execute on function public.admin_delete_campaign(uuid, text) from public, anon;
grant execute on function public.admin_delete_campaign(uuid, text) to authenticated;

-- What the delete would remove (shown before confirming).
create or replace function public.admin_delete_campaign_preview(p_campaign_id uuid) returns jsonb
language plpgsql stable security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return jsonb_build_object(
    'submissions', (select count(*) from public.submissions where campaign_id = p_campaign_id),
    'creators', (select count(*) from public.campaign_creators where campaign_id = p_campaign_id and status = 'joined'),
    'has_earnings', exists (select 1 from public.earnings where campaign_id = p_campaign_id),
    'has_subscription', exists (select 1 from public.brand_subscriptions where campaign_id = p_campaign_id));
end $$;
revoke execute on function public.admin_delete_campaign_preview(uuid) from public, anon;
grant execute on function public.admin_delete_campaign_preview(uuid) to authenticated;
