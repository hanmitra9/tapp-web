-- 0101: "Sisa budget %" rounded to the nearest whole percent, so the first approvals (e.g. 99.66% left) still read 100%.
-- Round down instead: any credited clip shows the budget going down right away.
create or replace function private.budget_left_pct(p_budget bigint, p_earned bigint)
returns integer language sql immutable set search_path = pg_catalog as $$
  select greatest(0, least(100, floor(100.0 * (coalesce(p_budget, 0) - coalesce(p_earned, 0)) / nullif(p_budget, 0))))::int
$$;
