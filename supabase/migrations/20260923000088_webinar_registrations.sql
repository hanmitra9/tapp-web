-- TAPP · 0088 · Free webinar registration from the website (/webinar), listed in Admin → Webinar.
-- Same shape as meeting booking: the table is closed to everyone except admins; signed-out visitors only reach it
-- through one validated RPC, register_webinar(). One registration per WhatsApp number (normalised to +62…) per event (a repeat submit
-- just updates the row), with a global hourly brake against spam.

set search_path = public, extensions;

create table public.webinar_registrations (
  id          uuid primary key default gen_random_uuid(),
  event       text not null default 'side-hustle-2026-12-27' check (event ~ '^[a-z0-9-]{3,60}$'),
  name        text not null check (char_length(name) between 2 and 80),
  whatsapp    text not null check (whatsapp ~ '^\+?[0-9][0-9 -]{7,19}$'),
  email       text check (email is null or (char_length(email) <= 160 and email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$')),
  city        text not null check (char_length(city) between 2 and 60),
  age_range   text not null check (age_range in ('<18', '18-22', '23-27', '28-35', '>35')),
  occupation  text not null check (occupation in ('pelajar', 'mahasiswa', 'karyawan', 'freelancer', 'belum-bekerja', 'lainnya')),
  platforms   text[] not null check (cardinality(platforms) between 1 and 3 and platforms <@ array['tiktok', 'instagram', 'youtube']),
  handle      text check (handle is null or char_length(handle) <= 60),
  experience  text not null check (experience in ('belum', 'pernah', 'rutin')),
  source      text not null check (source in ('instagram', 'tiktok', 'teman', 'discord', 'lainnya')),
  question    text check (question is null or char_length(question) <= 500),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);
create unique index webinar_registrations_event_wa_key on public.webinar_registrations(event, whatsapp);   -- stored normalised as +62…
create index webinar_registrations_event_idx on public.webinar_registrations(event, created_at desc);

alter table public.webinar_registrations enable row level security;
revoke all on public.webinar_registrations from public, anon, authenticated;
grant select on public.webinar_registrations to authenticated;
create policy webinar_registrations_admin_read on public.webinar_registrations for select to authenticated using ((select public.is_admin()));

create or replace function public.register_webinar(
  p_name text, p_whatsapp text, p_city text, p_age_range text, p_occupation text, p_platforms text[],
  p_experience text, p_source text, p_email text default null, p_handle text default null, p_question text default null,
  p_event text default 'side-hustle-2026-12-27'
) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare r public.webinar_registrations;
  v_wa text := '+' || regexp_replace(regexp_replace(coalesce(p_whatsapp, ''), '[^0-9]', '', 'g'), '^0', '62');
begin
  if p_event <> 'side-hustle-2026-12-27' then raise exception 'webinar_closed'; end if;
  if (select count(*) from public.webinar_registrations where created_at > now() - interval '1 hour') >= 300 then raise exception 'webinar_rate_limited'; end if;
  insert into public.webinar_registrations (event, name, whatsapp, email, city, age_range, occupation, platforms, handle, experience, source, question)
  values (p_event, trim(p_name), v_wa, nullif(lower(trim(p_email)), ''), trim(p_city), p_age_range, p_occupation,
          (select array_agg(distinct x) from unnest(p_platforms) x), nullif(trim(p_handle), ''), p_experience, p_source, nullif(trim(p_question), ''))
  on conflict (event, whatsapp) do update set
    name = excluded.name, email = excluded.email, city = excluded.city, age_range = excluded.age_range, occupation = excluded.occupation,
    platforms = excluded.platforms, handle = excluded.handle, experience = excluded.experience, source = excluded.source,
    question = coalesce(excluded.question, webinar_registrations.question), updated_at = now()
  returning * into r;
  return jsonb_build_object('id', r.id, 'event', r.event);
exception when check_violation or not_null_violation then raise exception 'webinar_invalid';
end $$;
revoke execute on function public.register_webinar(text, text, text, text, text, text[], text, text, text, text, text, text) from public;
grant execute on function public.register_webinar(text, text, text, text, text, text[], text, text, text, text, text, text) to anon, authenticated;
