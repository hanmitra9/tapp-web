-- 0095: two admin pages failed with 403 (seen in the API logs):
--  * Blacklist read public.blocklist, which had an admin-only RLS policy but no SELECT grant.
--  * Campaign edit selects ugc_brief and max_submissions_per_creator, columns the column-level grant left out.
-- Both are safe to grant: blocklist rows stay admin-only through RLS; the two campaign columns are shown to creators already.
grant select on public.blocklist to authenticated;
grant select (ugc_brief, max_submissions_per_creator) on public.campaigns to authenticated;
