-- PostgREST sessions load pg_safeupdate, which rejects an UPDATE with no WHERE clause ("UPDATE requires a WHERE clause").
-- private.discord_config is a single-row table and five functions updated it without WHERE, so anything that posts to
-- Discord from an API call failed, e.g. approving a clip in admin (approval → Discord notification → error → rollback).
-- Add "where true" to each of those statements; nothing else in the functions changes.
do $$
declare r record; d text; n int := 0;
begin
  for r in
    select p.oid from pg_proc p join pg_namespace s on s.oid = p.pronamespace
    where (s.nspname, p.proname) in (('public', 'admin_set_discord'), ('public', 'admin_set_discord_payout'),
                                     ('private', 'discord_post'), ('private', 'discord_dispatch'), ('private', 'discord_payout_dispatch'))
  loop
    d := regexp_replace(pg_get_functiondef(r.oid), '(update private\.discord_config set[^;]*?)\s*;', '\1 where true;', 'g');
    execute d;
    n := n + 1;
  end loop;
  if n <> 5 then raise exception 'expected 5 discord functions, found %', n; end if;
end $$;
