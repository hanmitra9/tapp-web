-- TAPP · 0099 · Lint fixes, first-party website analytics, client error log, admin broadcast.

-- ─────────────────────────────── 1. lint: fixed search_path ───────────────────────────────
alter function private.default_prizes(bigint) set search_path = public, extensions;
alter function private.discord_category_label(text) set search_path = public, extensions;
alter function private.names_match(text, text) set search_path = public, extensions;

-- ─────────────────────────────── 2. website analytics ───────────────────────────────
-- One row per page view from tappcreators.com (site/assets/links.js). Anonymous browser id only: no IP, no cookies.
create table if not exists public.site_visits (
  id           bigint generated always as identity primary key,
  created_at   timestamptz not null default now(),
  visitor_id   text not null,
  path         text not null,
  referrer     text,
  utm_source   text,
  utm_medium   text,
  utm_campaign text,
  device       text check (device in ('mobile', 'desktop'))
);
create index if not exists site_visits_created_idx on public.site_visits (created_at desc);
create index if not exists site_visits_visitor_idx on public.site_visits (visitor_id, created_at desc);
alter table public.site_visits enable row level security;   -- no policies: written by track_visit, read by admin RPC
revoke all on public.site_visits from anon, authenticated;

create or replace function public.track_visit(p_path text, p_ref text, p_vid text, p_utm_source text, p_utm_medium text,
  p_utm_campaign text, p_device text) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_path text := left(coalesce(nullif(btrim(p_path), ''), '/'), 200); v_vid text := left(btrim(coalesce(p_vid, '')), 64);
begin
  if v_vid !~ '^[A-Za-z0-9-]{8,64}$' or v_path !~ '^/' then return; end if;
  -- same browser, same page within 30 minutes = one view (reloads, back/forward)
  if exists (select 1 from public.site_visits where visitor_id = v_vid and path = v_path and created_at > now() - interval '30 minutes') then return; end if;
  -- runaway client guard
  if (select count(*) from public.site_visits where visitor_id = v_vid and created_at > now() - interval '1 hour') >= 120 then return; end if;
  insert into public.site_visits (visitor_id, path, referrer, utm_source, utm_medium, utm_campaign, device)
  values (v_vid, v_path, left(lower(nullif(btrim(p_ref), '')), 120), left(lower(nullif(btrim(p_utm_source), '')), 60),
          left(lower(nullif(btrim(p_utm_medium), '')), 60), left(nullif(btrim(p_utm_campaign), ''), 80),
          case when p_device in ('mobile', 'desktop') then p_device end);
end $$;
grant execute on function public.track_visit(text, text, text, text, text, text, text) to anon, authenticated;

-- Admin dashboard: visits, unique visitors, sign-ups and where people came from, for the last p_days days (WIB).
create or replace function public.admin_site_stats(p_days int default 7) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_from timestamptz; v_days int := least(greatest(coalesce(p_days, 7), 1), 90);
begin
  perform public.assert_admin();
  v_from := date_trunc('day', now() at time zone 'Asia/Jakarta') at time zone 'Asia/Jakarta' - make_interval(days => v_days - 1);
  return jsonb_build_object(
    'days', v_days,
    'views', (select count(*) from public.site_visits where created_at >= v_from),
    'visitors', (select count(distinct visitor_id) from public.site_visits where created_at >= v_from),
    'mobile_pct', (select round(100.0 * count(*) filter (where device = 'mobile') / greatest(count(*), 1)) from public.site_visits where created_at >= v_from),
    'signups', (select count(*) from public.creator_profiles where created_at >= v_from),
    'daily', coalesce((select jsonb_agg(jsonb_build_object('day', d::date, 'views', coalesce(v.views, 0), 'visitors', coalesce(v.visitors, 0), 'signups', coalesce(s.n, 0)) order by d)
      from generate_series((v_from at time zone 'Asia/Jakarta')::date, (now() at time zone 'Asia/Jakarta')::date, interval '1 day') g(d)
      left join (select (created_at at time zone 'Asia/Jakarta')::date as dday, count(*) views, count(distinct visitor_id) visitors
                 from public.site_visits where created_at >= v_from group by 1) v on v.dday = g.d::date
      left join (select (created_at at time zone 'Asia/Jakarta')::date as dday, count(*) n
                 from public.creator_profiles where created_at >= v_from group by 1) s on s.dday = g.d::date), '[]'::jsonb),
    'pages', coalesce((select jsonb_agg(x) from (select path, count(*) views, count(distinct visitor_id) visitors
      from public.site_visits where created_at >= v_from group by path order by 2 desc limit 10) x), '[]'::jsonb),
    'sources', coalesce((select jsonb_agg(x) from (select coalesce(utm_source, referrer, 'langsung') source, count(distinct visitor_id) visitors
      from public.site_visits where created_at >= v_from group by 1 order by 2 desc limit 10) x), '[]'::jsonb)
  );
end $$;
revoke execute on function public.admin_site_stats(int) from public, anon;
grant execute on function public.admin_site_stats(int) to authenticated;

-- ─────────────────────────────── 3. client error log ───────────────────────────────
create table if not exists public.client_errors (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  last_at     timestamptz not null default now(),
  hits        int not null default 1,
  user_id     uuid references auth.users (id) on delete set null,
  source      text not null default 'app',
  message     text not null,
  code        text,
  stack       text,
  context     text,
  path        text,
  ua          text,
  resolved_at timestamptz
);
create index if not exists client_errors_last_idx on public.client_errors (last_at desc);
alter table public.client_errors enable row level security;
revoke all on public.client_errors from anon, authenticated;

create or replace function public.log_client_error(p_source text, p_message text, p_code text, p_stack text, p_context text,
  p_path text, p_ua text) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare v_uid uuid := auth.uid(); v_msg text := left(btrim(coalesce(p_message, '')), 500); v_id bigint;
begin
  if v_msg = '' then return; end if;
  -- same error from the same user in the last 6 hours: count it instead of adding a row
  select id into v_id from public.client_errors
  where message = v_msg and coalesce(path, '') = coalesce(left(p_path, 200), '') and user_id is not distinct from v_uid
    and last_at > now() - interval '6 hours' and resolved_at is null
  order by last_at desc limit 1;
  if v_id is not null then
    update public.client_errors set hits = least(hits + 1, 100000), last_at = now() where id = v_id;
    return;
  end if;
  if (select count(*) from public.client_errors where created_at > now() - interval '1 minute') >= 200 then return; end if;   -- flood guard
  insert into public.client_errors (user_id, source, message, code, stack, context, path, ua)
  values (v_uid, case when p_source in ('app', 'admin', 'site') then p_source else 'app' end, v_msg, left(p_code, 60),
          left(p_stack, 2000), left(p_context, 120), left(p_path, 200), left(p_ua, 200));
end $$;
grant execute on function public.log_client_error(text, text, text, text, text, text, text) to anon, authenticated;

-- Admin: errors grouped by message (open ones first), with how many people hit them.
create or replace function public.admin_client_errors(p_days int default 7) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return coalesce((select jsonb_agg(x order by x.resolved, x.last_at desc) from (
    select e.message, max(e.code) code, max(e.context) context, sum(e.hits) hits, count(distinct e.user_id) users,
           min(e.created_at) first_at, max(e.last_at) last_at, bool_and(e.resolved_at is not null) resolved,
           (array_agg(e.path order by e.last_at desc))[1] path, (array_agg(e.stack order by e.last_at desc))[1] stack,
           (array_agg(e.ua order by e.last_at desc))[1] ua
    from public.client_errors e
    where e.last_at > now() - make_interval(days => least(greatest(coalesce(p_days, 7), 1), 90))
    group by e.message
    limit 200) x), '[]'::jsonb);
end $$;
revoke execute on function public.admin_client_errors(int) from public, anon;
grant execute on function public.admin_client_errors(int) to authenticated;

create or replace function public.admin_resolve_client_error(p_message text) returns int
language plpgsql security definer set search_path = public, extensions as $$
declare n int;
begin
  perform public.assert_admin();
  update public.client_errors set resolved_at = now() where message = p_message and resolved_at is null;
  get diagnostics n = row_count;
  return n;
end $$;
revoke execute on function public.admin_resolve_client_error(text) from public, anon;
grant execute on function public.admin_resolve_client_error(text) to authenticated;

-- ─────────────────────────────── 4. admin broadcast ───────────────────────────────
-- In-app notification (+ web push via the notifications trigger) and optional email to a creator segment.
create or replace function private.broadcast_targets(p_segment text)
returns table (user_id uuid, email text, email_ok boolean, full_name text)
language sql stable security definer set search_path = public, extensions as $$
  select cp.user_id, u.email, u.email_confirmed_at is not null, p.full_name
  from public.creator_profiles cp
  join public.profiles p on p.id = cp.user_id
  left join auth.users u on u.id = cp.user_id
  where cp.status = 'active'
    and case p_segment
      when 'all' then true
      when 'unverified' then not exists (select 1 from public.creator_platforms x where x.creator_id = cp.user_id and x.verified_at is not null)
      when 'no_payout' then not exists (select 1 from public.creator_payout_methods m where m.creator_id = cp.user_id)
      when 'founding' then p.founding_clipper_at is not null
      when 'no_clip' then not exists (select 1 from public.submissions s where s.creator_id = cp.user_id)
      else false end
$$;
revoke execute on function private.broadcast_targets(text) from public, anon, authenticated;

create or replace function public.admin_broadcast_preview(p_segment text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return (select jsonb_build_object('recipients', count(*), 'emailable', count(*) filter (where email_ok)) from private.broadcast_targets(p_segment));
end $$;
revoke execute on function public.admin_broadcast_preview(text) from public, anon;
grant execute on function public.admin_broadcast_preview(text) to authenticated;

create or replace function public.admin_broadcast(p_segment text, p_title text, p_body text, p_link text, p_email boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare v_admin uuid := public.assert_admin(); v_id uuid := gen_random_uuid(); r record; n int := 0; m int := 0;
  v_title text := btrim(coalesce(p_title, '')); v_body text := btrim(coalesce(p_body, '')); v_link text := nullif(btrim(p_link), '');
begin
  if v_title = '' or v_body = '' then raise exception 'title_required'; end if;
  if length(v_title) > 120 or length(v_body) > 1000 then raise exception 'too_long'; end if;
  if v_link is not null and v_link !~ '^/[A-Za-z0-9/_\-?=&.]*$' then raise exception 'cta_url_invalid'; end if;
  if p_segment not in ('all', 'unverified', 'no_payout', 'founding', 'no_clip') then raise exception 'invalid_data'; end if;
  for r in select * from private.broadcast_targets(p_segment) loop
    perform public.notify(r.user_id, 'broadcast', v_title, v_body, jsonb_build_object('broadcast_id', v_id, 'link', v_link));
    n := n + 1;
    if p_email and r.email_ok and r.email is not null then
      perform public.send_app_email('broadcast', r.email,
        jsonb_build_object('name', r.full_name, 'title', v_title, 'body', v_body, 'link', v_link), 'broadcast:' || v_id || ':' || r.user_id);
      m := m + 1;
    end if;
  end loop;
  perform public.write_audit('broadcast.send', 'broadcast', v_id, null,
    jsonb_build_object('segment', p_segment, 'title', v_title, 'body', v_body, 'link', v_link, 'notified', n, 'emailed', m));
  return jsonb_build_object('id', v_id, 'notified', n, 'emailed', m);
end $$;
revoke execute on function public.admin_broadcast(text, text, text, text, boolean) from public, anon;
grant execute on function public.admin_broadcast(text, text, text, text, boolean) to authenticated;

-- Recent broadcasts for the admin list (from the audit log).
create or replace function public.admin_broadcasts() returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform public.assert_admin();
  return coalesce((select jsonb_agg(jsonb_build_object('at', a.created_at, 'segment', a.after->>'segment', 'title', a.after->>'title',
    'notified', (a.after->>'notified')::int, 'emailed', (a.after->>'emailed')::int) order by a.created_at desc)
    from (select * from public.audit_logs where action = 'broadcast.send' order by created_at desc limit 20) a), '[]'::jsonb);
end $$;
revoke execute on function public.admin_broadcasts() from public, anon;
grant execute on function public.admin_broadcasts() to authenticated;
