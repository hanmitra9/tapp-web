-- TAPP · 0085 · Finished campaigns, shown as a portfolio on the website's Campaigns page and in the app.
-- Public (no login): brand, logo, title, banner, rate, platforms, end date. No spend or result numbers.

set search_path = public, extensions;

create or replace function public.public_finished_campaigns()
returns table (id uuid, title text, brand_name text, brand_logo text, category text, content_type text, cpm bigint,
               platforms text[], banner_url text, ended_at timestamptz)
language sql stable security definer set search_path = public, extensions as $$
  select c.id, c.title, b.name, b.logo_url, c.category, c.content_type, c.cpm,
    array(select k.platform::text from public.campaign_platforms k where k.campaign_id = c.id order by 1),
    c.banner_url, coalesce(c.ends_at, c.updated_at)
  from public.campaigns c join public.brands b on b.id = c.brand_id
  where c.status = 'completed' and b.status = 'active'
  order by coalesce(c.ends_at, c.updated_at) desc
  limit 12
$$;
revoke execute on function public.public_finished_campaigns() from public;
grant execute on function public.public_finished_campaigns() to anon, authenticated;
