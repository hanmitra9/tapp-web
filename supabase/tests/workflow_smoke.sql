-- End-to-end workflow + abuse cases. Run against a local DB with _local_stubs.sql applied.
\set ON_ERROR_STOP 1
create or replace function pg_temp.act(uid uuid) returns void language sql as $$ select set_config('request.jwt.claim.sub', uid::text, false) $$;
create or replace function pg_temp.expect_error(sql text, code text) returns void language plpgsql as $$
begin
  begin execute sql; exception when others then
    if sqlerrm like code || '%' then raise notice 'ok  (blocked: %)', sqlerrm; return; end if;
    raise exception 'expected % but got: %', code, sqlerrm;
  end;
  raise exception 'expected error % but statement succeeded: %', code, sql;
end $$;
grant execute on all functions in schema pg_temp to authenticated;

-- users: admin, brand, creator A, creator B
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values
 ('00000000-0000-0000-0000-00000000000a','admin@tapp.id', now(), '{"full_name":"Admin"}'),
 ('00000000-0000-0000-0000-00000000000b','brand@acme.id', now(), '{"full_name":"Brand"}'),
 ('00000000-0000-0000-0000-0000000000c1','c1@x.id', now(), '{"full_name":"Creator One"}'),
 ('00000000-0000-0000-0000-0000000000c2','c2@x.id', null,  '{"full_name":"Creator Two"}');
update profiles set role='admin' where id='00000000-0000-0000-0000-00000000000a';
update app_settings set value = 'false'::jsonb where key = 'require_admin_mfa';   -- MFA has its own section at the end
update app_settings set value = '100'::jsonb where key = 'creator_share_pct';    -- brand price = creator rate until the pricing section
update app_settings set value = '0'::jsonb where key = 'budget_fee_pct';         -- no budget fee until the pricing section
update profiles set role='brand' where id='00000000-0000-0000-0000-00000000000b';
insert into brands (id,name,slug) values ('10000000-0000-0000-0000-000000000001','Acme Finance','acme');
insert into brand_members values ('10000000-0000-0000-0000-000000000001','00000000-0000-0000-0000-00000000000b','owner');

set role authenticated;

-- Creator 1 onboarding
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$update creator_profiles set status='active' where user_id=auth.uid()$$, 'permission denied');
select pg_temp.expect_error($$update profiles set role='admin' where id=auth.uid()$$, 'permission denied');
insert into creator_platforms (creator_id,platform,handle,is_primary) values (auth.uid(),'tiktok','kingclips',true);
insert into creator_payout_methods (creator_id,kind,provider,account_name,account_number) values (auth.uid(),'bank','BCA','Creator One','1234567890');
select pg_temp.expect_error($$select join_campaign('20000000-0000-0000-0000-000000000001')$$, 'creator_not_eligible:pending');
select status from complete_creator_onboarding('Creator One','king.clips','ID','tiktok',array['finance'],array['podcast'],'fast cuts','{}','intermediate');

-- Creator 2 not verified
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select pg_temp.expect_error($$select complete_creator_onboarding('C2','c.two','ID','tiktok',array['finance'],null,null,null,null)$$, 'email_not_verified');
select pg_temp.expect_error($$insert into creator_platforms (creator_id,platform,handle) values (auth.uid(),'tiktok','KINGCLIPS')$$, 'duplicate key');

-- Brand drafts campaign
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
insert into campaigns (id,brand_id,title,category,cpm,budget,created_by,submission_deadline)
 values ('20000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','Finance podcast clips','finance',3000,600000,auth.uid(), now()+interval '30 days');
insert into campaign_platforms values ('20000000-0000-0000-0000-000000000001','tiktok');
insert into campaign_assets (campaign_id,kind,title,url) values ('20000000-0000-0000-0000-000000000001','video','Ep. 12 raw','https://drive.example/ep12');
select status from submit_campaign_for_approval('20000000-0000-0000-0000-000000000001');
update campaigns set budget=1 where id='20000000-0000-0000-0000-000000000001';  -- RLS: 0 rows (no longer draft)
select pg_temp.expect_error($$select budget from campaigns$$, 'permission denied');   -- money columns are not readable
reset role; select budget from campaigns where id='20000000-0000-0000-0000-000000000001'; set role authenticated;

-- Admin approves creator + campaign
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select status from admin_set_creator_status('00000000-0000-0000-0000-0000000000c1','active');
select status from admin_set_campaign_status('20000000-0000-0000-0000-000000000001','active');

-- Creator joins & submits
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as assets_before_join from campaign_assets;
select status from join_campaign('20000000-0000-0000-0000-000000000001');
select status from join_campaign('20000000-0000-0000-0000-000000000001'); -- idempotent
select count(*) as assets_after_join from campaign_assets;
select pg_temp.expect_error($$select submit_content('20000000-0000-0000-0000-000000000001','tiktok','not a url',now())$$,'invalid_url');
select pg_temp.expect_error($$select submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://www.instagram.com/reel/Abc123/',now())$$,'url_platform_mismatch');
select pg_temp.expect_error($$select submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://vm.tiktok.com/ZSabc/',now())$$,'short_link_not_allowed');
select pg_temp.expect_error($$select submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://www.tiktok.com/@kingclips/video/7412',now()-interval '3 days')$$,'published_before_join');
select id as sub_id, status, normalized_url from submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://www.TikTok.com/@kingclips/video/7412?is_from_webapp=1',now()) \gset
select (select id from submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://tiktok.com/@kingclips/video/7412/',now())) = :'sub_id' as retry_is_idempotent;
select pg_temp.expect_error(format($$select admin_review_submission(%L,'approved')$$, :'sub_id'),'forbidden');
select pg_temp.expect_error($$insert into earnings (creator_id,campaign_id,submission_id,snapshot_id,qualified_views_delta,cpm,amount,status,available_at) values (auth.uid(),'20000000-0000-0000-0000-000000000001',gen_random_uuid(),gen_random_uuid(),1,1,999999,'available',now())$$,'permission denied');

-- Admin reviews, records metrics, qualifies
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error(format($$select admin_review_submission(%L,'rejected')$$, :'sub_id'),'reason_required');
select status from admin_review_submission(:'sub_id','approved');
select id as metric_id from admin_record_metrics(:'sub_id', 250000, 9000, 300, 120, 80) \gset
select status from submissions where id = :'sub_id';
select pg_temp.expect_error(format($$select admin_qualify_views(%L,%L,300000)$$, :'sub_id', :'metric_id'),'qualified_exceeds_raw');
select qualified_views, budget_capped from admin_qualify_views(:'sub_id', :'metric_id', 185000, 'bot filter');
select earned, qualified_views from submissions where id = :'sub_id';            -- expect 555000 / 185000
-- more views → budget cap (600k budget, 555k used)
select id as metric2 from admin_record_metrics(:'sub_id', 400000) \gset
select qualified_views, budget_capped from admin_qualify_views(:'sub_id', :'metric2', 300000);
select budget, earned, status, status_reason from admin_campaigns where id='20000000-0000-0000-0000-000000000001';  -- earned 600000, ending
select pg_temp.expect_error($$update content_metrics set views = 1$$,'permission denied');
reset role; select pg_temp.expect_error($$update content_metrics set views = 1$$,'append_only'); set role authenticated;

-- Wallet (0045): accepted views are credited to the balance; the creator withdraws (flat fee, level bonus on top).
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select * from my_earnings_summary;
select pg_temp.expect_error($$select request_payout(gen_random_uuid())$$,'payout_below_minimum');      -- still on hold
select pg_temp.expect_error(format($$select admin_credit_submission(%L, 300000)$$, :'sub_id'),'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error(format($$select admin_credit_submission(%L, 100)$$, :'sub_id'),'views_below_paid');
select pg_temp.expect_error(format($$select admin_pay_submission(%L, 300000, 'X')$$, :'sub_id'),'use_admin_credit_submission');
select status from admin_credit_submission(:'sub_id', 300000);                       -- completed
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
do $$ begin if (select available from my_earnings_summary) <> 600000 then raise exception 'credit should be withdrawable'; end if; end $$;
select id as payout_id, amount, fee, bonus, net_amount, status from request_payout(gen_random_uuid()) \gset
select pg_temp.expect_error($$select request_payout(gen_random_uuid())$$,'payout_already_open');
do $$ declare p public.payout_requests; begin
  select * into p from payout_requests order by created_at desc limit 1;
  if p.amount <> 600000 or p.fee <> 5000 or p.fee_pct <> 0 then raise exception 'withdrawal fee should be the flat 5.000 only: % % %', p.amount, p.fee, p.fee_pct; end if;
  if p.bonus <> round(p.amount * tier_bonus_pct(p.fee_tier) / 100) then raise exception 'bonus wrong'; end if;
  if p.net_amount <> p.amount + p.bonus - p.fee then raise exception 'net wrong'; end if;
end $$;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error(format($$select admin_update_payout(%L,'paid', null, ' ')$$, :'payout_id'),'reference_required');
select status from admin_update_payout(:'payout_id', 'paid', null, 'BCA-TRX-88231');   -- straight from the queue
select pg_temp.expect_error(format($$select admin_update_payout(%L,'paid', null, 'again')$$, :'payout_id'),'invalid_transition');
reset role; select earned, paid from campaigns where id='20000000-0000-0000-0000-000000000001'; set role authenticated;

select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select * from my_earnings_summary;
select campaign_title, amount, fee, bonus, net_amount, processed_reference from my_payments;
do $$ begin if (select count(*) from my_payments) <> 1 or (select net_amount from my_payments) <> 600000 + (select bonus from my_payments) - (select fee from my_payments) then raise exception 'my_payments wrong'; end if; end $$;
select type, body from notifications order by created_at;
select count(*) as audit_rows_visible_to_creator from audit_logs;  -- expect 0

-- ── Phase 2: profile ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select is_username_available('king.clips') as taken_expect_f, is_username_available('KING.CLIPS') as case_expect_f,
       is_username_available('admin') as reserved_expect_f, is_username_available('new.creator') as free_expect_t,
       is_username_available('ab') as short_expect_f;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select is_username_available('king.clips') as own_expect_t;
select pg_temp.expect_error($$update profiles set username='admin' where id=auth.uid()$$, 'new row for relation "profiles" violates check');
select pg_temp.expect_error($$update creator_profiles set niches=array['a','b','c','d'] where user_id=auth.uid()$$, 'new row for relation "creator_profiles" violates check');
insert into creator_platforms (creator_id,platform,handle) values (auth.uid(),'instagram','king.ig');
-- the rest of this suite keeps working with c1's clip as a live, tracked one (as before 0035's direct payout)
reset role; update submissions set status = 'tracking' where id = :'sub_id'; set role authenticated;
delete from creator_platforms where creator_id=auth.uid() and platform='tiktok';   -- has a tracking submission → RLS keeps it
select count(*) as tiktok_kept_expect_1 from creator_platforms where platform='tiktok';
update creator_profiles set main_platform='instagram' where user_id=auth.uid();
delete from creator_platforms where creator_id=auth.uid() and platform='instagram';
select main_platform as main_fallback_expect_tiktok from creator_profiles;
select campaigns_joined, submissions, approved, qualified_views, total_earned from my_creator_stats;

-- ── Phase 3: marketplace ──
reset role;
insert into campaigns (id,brand_id,title,category,content_type,cpm,budget,status,submission_deadline) values
 ('20000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000001','Crypto explainer clips','crypto','ugc',5000,1000000,'active', now()+interval '3 days'),
 ('20000000-0000-0000-0000-000000000003','10000000-0000-0000-0000-000000000001','Finance podcast S2','finance','clipping',2500,2000000,'active', now()+interval '20 days'),
 ('20000000-0000-0000-0000-000000000004','10000000-0000-0000-0000-000000000001','YouTube only','finance','clipping',9000,2000000,'active', null);
insert into campaign_platforms values ('20000000-0000-0000-0000-000000000002','tiktok'),('20000000-0000-0000-0000-000000000003','tiktok'),
 ('20000000-0000-0000-0000-000000000003','instagram'),('20000000-0000-0000-0000-000000000004','youtube');
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select title, match_score, match_reasons, joined from campaign_feed();                        -- S2 first; YouTube-only hidden; ending campaign hidden
select title from campaign_feed(p_sort => 'cpm');                                             -- crypto (5000) first
select title from campaign_feed(p_categories => array['crypto']);
select title from campaign_feed(p_ending_within_days => 7);
select count(*) as yt_filter_expect_0 from campaign_feed(p_platforms => array['youtube']::platform[]);
select get_campaign('20000000-0000-0000-0000-000000000004')->>'join_block' as block_expect_platform;
select get_campaign('20000000-0000-0000-0000-000000000003')->>'join_block' as block_expect_null;
select status from join_campaign('20000000-0000-0000-0000-000000000003');
select (get_campaign('20000000-0000-0000-0000-000000000003')->'membership'->>'status') as member_expect_joined,
       (get_campaign('20000000-0000-0000-0000-000000000003')->>'creators_joined') as joined_count;
select creator_home();
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) as unverified_feed from campaign_feed();                                      -- c2 has no platforms → 0
select get_campaign('20000000-0000-0000-0000-000000000003')->>'join_block' as block_expect_creator;
select pg_temp.expect_error($$select get_campaign('20000000-0000-0000-0000-0000000000ff')$$, 'campaign_not_found');

-- ── Phase 4: submissions ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select id as s2 from submit_content('20000000-0000-0000-0000-000000000003','tiktok','https://www.tiktok.com/@kingclips/video/9001',now()) \gset
select (select id from submit_content('20000000-0000-0000-0000-000000000003','tiktok','https://tiktok.com/@kingclips/video/9001?x=1',now())) = :'s2' as idempotent_expect_t;
select pg_temp.expect_error($$select submit_content('20000000-0000-0000-0000-000000000001','tiktok','https://www.tiktok.com/@kingclips/video/9002',now())$$,'campaign_not_accepting');
select pg_temp.expect_error(format($$select resubmit_content(%L,'tiktok','https://www.tiktok.com/@kingclips/video/9003',now())$$, :'s2'),'submission_not_editable');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select status from admin_review_submission(:'s2','needs_changes','Tambahkan tag brand di caption.');
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select status, review_reason from my_submissions where id = :'s2';
select status, post_url from resubmit_content(:'s2','tiktok','https://www.tiktok.com/@kingclips/video/9003',now(),'@ruangcuan');
select pg_temp.expect_error(format($$select resubmit_content(%L,'tiktok','https://www.tiktok.com/@kingclips/video/7412',now())$$, :'s2'),'submission_not_editable');
select withdraw_submission(:'s2');
select count(*) as withdrawn_expect_0 from submissions where id = :'s2';
select status from submit_content('20000000-0000-0000-0000-000000000003','tiktok','https://www.tiktok.com/@kingclips/video/9003',now());
select pg_temp.expect_error($$select withdraw_submission((select id from submissions where normalized_url like '%7412'))$$,'submission_not_editable');
select campaign_title, status, raw_views, qualified_views, earned from my_submissions order by created_at;
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) as other_creator_sees_expect_0 from my_submissions;
select pg_temp.expect_error($$select check_submission('20000000-0000-0000-0000-000000000003', auth.uid(), 'tiktok', 'x', now(), null)$$,'permission denied');

-- ── Phase 5: verification read models ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select campaign_title, creator_username, account_handle, status, views, metric_count, creator_approved from admin_submissions order by created_at;
select * from admin_queue_counts;
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) as c2_sees_expect_0 from admin_submissions;
select pg_temp.expect_error($$select admin_verify_platform((select id from creator_platforms limit 1), true)$$,'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select verified_at is not null as verified_expect_t from admin_verify_platform((select id from creator_platforms where handle='kingclips'), true);

-- ── Phase 6: performance ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as days_expect_30, sum(qualified_gain) as q_gain, sum(earned) as earned from my_daily_performance(30, 'Asia/Makassar');
select title, posts, approved_posts, raw_views, qualified_views, earned, engagements, gain_7d from my_campaign_performance();
select count(*) as bad_tz_falls_back from my_daily_performance(7, 'Not/AZone');
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) as c2_campaigns_expect_0 from my_campaign_performance();

-- ── Phase 7: payouts ops + notifications ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select mark_notifications_read() as marked;
select count(*) filter (where read_at is null) as unread_expect_0 from notifications;
reset role;
-- new campaign alert: brand submits, admin approves → c1 (active, finance niche, tiktok) is alerted, c2 isn't
insert into campaigns (id, brand_id, title, category, cpm, budget, status, submission_deadline)
  values ('20000000-0000-0000-0000-000000000009','10000000-0000-0000-0000-000000000001','Finance alert test','finance',2000,1000000,'pending_approval', now()+interval '10 days');
insert into campaign_platforms values ('20000000-0000-0000-0000-000000000009','tiktok');
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select status from admin_set_campaign_status('20000000-0000-0000-0000-000000000009','active');
reset role;
select user_id::text like '%c1' as to_c1, type, body from notifications where type = 'campaign_new' order by created_at;
set role authenticated;
select amount, status, creator_username, ledger_matches from admin_payouts;
select payouts_open from admin_queue_counts;

-- ── Phase 8: control center ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select id as draft_id, status from upsert_campaign_draft(null, jsonb_build_object(
  'brand_id','10000000-0000-0000-0000-000000000001','title','Draft by admin','category','crypto','content_type','ugc',
  'cpm',2500,'budget',5000000,'platforms',jsonb_build_array('tiktok','youtube'),
  'guidelines_do',jsonb_build_array('Hook cepat',''),'rules',jsonb_build_array(jsonb_build_object('kind','requirement','body','9:16')))) \gset
select platforms, status from admin_campaigns where id = :'draft_id';
select set_campaign_ugc_brief(:'draft_id', jsonb_build_object('narrative','  Cerita pakai produk  ','face','show','duration_min','30','junk','x','cta',''));
select (get_campaign(:'draft_id')->>'content_type') as ugc_kind, get_campaign(:'draft_id')->'ugc_brief' as ugc_brief;
select pg_temp.expect_error(format($$select upsert_campaign_draft(%L, '{"title":"x","cpm":1,"budget":1,"content_type":"vlog"}'::jsonb)$$, :'draft_id'), 'new row for relation "campaigns" violates check constraint "campaigns_content_type_kind"');
select title, cpm from upsert_campaign_draft(:'draft_id', jsonb_build_object('title','Draft v2','cpm',3000,'budget',5000000,'platforms',jsonb_build_array('tiktok')));
select status from submit_campaign_for_approval(:'draft_id');
select pg_temp.expect_error(format($$select upsert_campaign_draft(%L, '{"title":"x","cpm":1,"budget":1}'::jsonb)$$, :'draft_id'), 'terms_locked_after_draft');
select title from admin_update_campaign_copy(:'draft_id', '{"title":"Draft v3 (copy edit)"}'::jsonb);
select id as del_id from upsert_campaign_draft(null, jsonb_build_object('brand_id','10000000-0000-0000-0000-000000000001','title','Delete me','cpm',1000,'budget',100000,'platforms',jsonb_build_array('tiktok'))) \gset
select admin_delete_campaign(:'del_id');
do $$ begin if exists (select 1 from campaigns where title = 'Delete me') then raise exception 'campaign should be deleted'; end if; end $$;
select (admin_delete_campaign_preview('20000000-0000-0000-0000-000000000001') ->> 'submissions')::int > 0 as preview_counts_subs;
select campaigns_pending, disputes_open, tickets_open from admin_queue_counts;
-- creator raises a ticket + dispute
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
insert into support_tickets (user_id, category, subject, body) values (auth.uid(), 'payout', 'Pencairan', 'Kapan dana saya masuk ya?');
insert into disputes (raised_by, submission_id, reason)
  select auth.uid(), id, 'Postingan saya masih publik, mohon dicek ulang.' from submissions where normalized_url like '%7412' limit 1;
select pg_temp.expect_error($$insert into disputes (raised_by, submission_id, reason) select auth.uid(), id, 'Duplikat keberatan untuk tes.' from submissions where normalized_url like '%7412' limit 1$$, 'duplicate key');
select pg_temp.expect_error($$select upsert_campaign_draft(null, '{"brand_id":"10000000-0000-0000-0000-000000000001","title":"x","cpm":1,"budget":1}'::jsonb)$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select status from admin_resolve_dispute((select id from disputes limit 1), 'under_review', null);
select pg_temp.expect_error($$select admin_resolve_dispute((select id from disputes limit 1), 'resolved', '')$$, 'reason_required');
select status, resolution from admin_resolve_dispute((select id from disputes limit 1), 'resolved', 'Sudah dicek, metrik diperbarui.');
select status, admin_reply from admin_reply_ticket((select id from support_tickets limit 1), 'Pencairan diproses 1–3 hari kerja.', 'resolved');
select action, entity_type, actor_username from admin_audit_logs order by id desc limit 3;
select platform, submissions, qualified_views from campaign_platform_breakdown('20000000-0000-0000-0000-000000000001');

-- ── Phase 9: audit coverage + product events ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
update creator_payout_methods set account_number = '9876543210' where creator_id = auth.uid();
select count(*) as creator_sees_events_expect_0 from product_events;
reset role;
select action, after->>'account_last4' as last4, after ? 'account_number' as leaked_expect_f from audit_logs where entity_type = 'creator_payout_methods' order by id desc limit 1;
update profiles set role = 'brand' where id = '00000000-0000-0000-0000-0000000000c2';
select action, before->>'role' as before, after->>'role' as after from audit_logs where action = 'profiles.update' order by id desc limit 1;
select event, count(*) from product_events group by event order by event;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select signed_up, onboarded, approved, joined_campaign, submitted, approved_submission, earned, paid_out from admin_creator_funnel;
select count(*) > 0 as admin_sees_events from product_events;

-- ── Brand portal ──
reset role;
insert into auth.users (id, email, email_confirmed_at) values ('00000000-0000-0000-0000-0000000000b2','Owner@Ruangcuan.id', null);
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select email, role from admin_invite_brand_member('10000000-0000-0000-0000-000000000001', 'owner@ruangcuan.id', 'owner');
select kind, email from admin_brand_people('10000000-0000-0000-0000-000000000001') order by kind;
select pg_temp.act('00000000-0000-0000-0000-0000000000b2');
select claim_brand_invites() as claimed_unverified_expect_0;
reset role; update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000000b2'; set role authenticated;
select claim_brand_invites() as claimed_expect_1;
select role from profiles where id = auth.uid();
select name, role from my_brands();
select title, status, spent, approved, qualified_views from brand_campaigns();
select title, raw_views, qualified_views, pending_views, excluded_views, spent, platform_fee, total_cost, effective_cpm, cpm from brand_campaigns();
do $$ declare r record; begin
  for r in select * from brand_campaigns() loop
    if r.raw_views < r.qualified_views + r.pending_views and r.excluded_views <> 0 then raise exception 'views breakdown inconsistent'; end if;
    if r.excluded_views <> greatest(r.raw_views - r.qualified_views - r.pending_views, 0) then raise exception 'excluded wrong'; end if;
    if r.platform_fee <> round(r.spent * platform_fee_pct() / 100) or r.total_cost <> r.spent + r.platform_fee then raise exception 'fee wrong'; end if;
    if r.fee_pct <> 0 or r.total_cost <> r.spent then raise exception 'brand price is all-in (no separate fee)'; end if;
    if r.raw_views > 0 and r.effective_cpm <> round(r.spent * 1000.0 / r.raw_views) then raise exception 'effective cpm wrong'; end if;
  end loop;
end $$;
select daily_report as daily_on_default from my_brands();
select set_brand_daily_report('10000000-0000-0000-0000-000000000001', false);
select daily_report as daily_off_expect_f from my_brands();
select set_brand_daily_report('10000000-0000-0000-0000-000000000001', true);
select sum(qualified_gain) as q, sum(spend) as spend from brand_daily(null, 30, 'Asia/Makassar');
select creator_username, qualified_views, spend from brand_top_clips('20000000-0000-0000-0000-000000000001');
select pg_temp.expect_error($$select brand_top_clips(gen_random_uuid())$$, 'forbidden');
select count(*) as brand_subs, count(*) filter (where status = 'pending_review') as pending from brand_submissions('20000000-0000-0000-0000-000000000001');
select pg_temp.expect_error($$select brand_submissions(gen_random_uuid())$$, 'forbidden');
select pg_temp.expect_error($$select join_campaign('20000000-0000-0000-0000-000000000003')$$, 'creator_not_eligible');
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as creator_sees_brand_campaigns_expect_0 from brand_campaigns();
select pg_temp.expect_error($$select admin_invite_brand_member('10000000-0000-0000-0000-000000000001','x@y.id')$$, 'forbidden');

-- ── Login verification pre-request ──
reset role;
select public.login_policy() as policy_off;
set role authenticated;
select set_config('request.jwt.claims', '{"role":"authenticated","amr":[{"method":"password","timestamp":1}]}', false);
select public.check_request() as off_password_ok;
reset role; update app_settings set value = 'true'::jsonb where key = 'require_login_otp'; set role authenticated;
select pg_temp.expect_error($$select public.check_request()$$, 'login_verification_required');
select set_config('request.jwt.claims', '{"role":"authenticated","amr":[{"method":"otp","timestamp":1}]}', false);
select public.check_request() as on_otp_ok;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
select public.check_request() as anon_ok;
reset role; update app_settings set value = 'false'::jsonb where key = 'require_login_otp';
select public.login_policy() as policy_back_off;

-- ── Admin allowlist ──
reset role;
insert into auth.users (id, email, email_confirmed_at) values ('00000000-0000-0000-0000-0000000000ad', 'TappCreators@gmail.com', null);
select role as before_verify from profiles where id = '00000000-0000-0000-0000-0000000000ad';
update auth.users set email_confirmed_at = now() where id = '00000000-0000-0000-0000-0000000000ad';
select role as after_verify_expect_admin from profiles where id = '00000000-0000-0000-0000-0000000000ad';
insert into auth.users (id, email, email_confirmed_at) values ('00000000-0000-0000-0000-0000000000ae', 'someone@else.id', now());
select role as other_expect_creator from profiles where id = '00000000-0000-0000-0000-0000000000ae';

-- ── Tier system: c1's one submission was re-qualified to 300000 (qualified_views is the submission's
-- latest value, not additive across re-qualifications) — lands in 'verified' (250k–1m) ──
select tier, lifetime_qualified_views from creator_profiles cp, lateral (select public.lifetime_qualified_views(cp.user_id)) lv(lifetime_qualified_views)
  where user_id = '00000000-0000-0000-0000-0000000000c1';   -- expect verified / 300000
select tier_for_views(0) as t0, tier_for_views(49999) as t1, tier_for_views(50000) as t2,
  tier_for_views(999999) as t3, tier_for_views(1000000) as t4, tier_for_views(99000000) as t5;
  -- expect new, new, rising, verified, proven, elite
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select tier, next_tier, views_to_next from my_tier_progress() q, lateral jsonb_to_record(q) as x(tier text, next_tier text, views_to_next bigint);
  -- expect verified / proven / 700000
reset role;

-- ── Auto-record foundation ──
-- connect_platform_account is no longer client-callable (0031: tokens only arrive via the server-side OAuth
-- exchange); exercise the rest of the surface with a connection row inserted directly.
select pg_temp.act('00000000-0000-0000-0000-0000000000c1'); set role authenticated;
select pg_temp.expect_error($$select connect_platform_account('tiktok','pu123','kingclips','tok_abc','ref_abc',3600,array['video.list'])$$, 'permission denied');
reset role;
insert into creator_platform_connections (creator_id, platform, platform_user_id, handle, status)
  values ('00000000-0000-0000-0000-0000000000c1', 'tiktok', 'pu123', 'kingclips', 'connected');
select pg_temp.act('00000000-0000-0000-0000-0000000000c1'); set role authenticated;
select platform, handle, status from my_platform_connections();                 -- expect tiktok / kingclips / connected
select count(*) as other_creators_rows_expect_0 from creator_platform_connections where creator_id <> auth.uid();  -- RLS hides them, no error
select pg_temp.expect_error($$insert into creator_platform_connections (creator_id, platform, platform_user_id) values (auth.uid(),'youtube','x')$$, 'permission denied');
-- service_role-only surface: a plain authenticated session must not see these.
select pg_temp.expect_error($$select * from due_for_auto_metrics()$$, 'permission denied');
select pg_temp.expect_error($$select get_platform_token(gen_random_uuid())$$, 'permission denied');
select pg_temp.expect_error(format($$select record_api_metrics(%L, 123)$$, :'sub_id'), 'permission denied');
reset role;
-- due_for_auto_metrics excludes it right now: admin_qualify_views above already set last_metrics_at = now()
-- (well inside the 180-minute cooldown). Back-date it to prove the function picks up a genuinely due submission.
update submissions set last_metrics_at = now() - interval '4 hours' where id = :'sub_id';
select submission_id, platform, platform_user_id from due_for_auto_metrics() where submission_id = :'sub_id';  -- expect 1 row now
select views, source from record_api_metrics(:'sub_id', 777777);
select views, source from content_metrics where submission_id = :'sub_id' order by created_at desc limit 1;  -- expect 777777 / api
select pg_temp.act('00000000-0000-0000-0000-0000000000c1'); set role authenticated;
select pg_temp.expect_error($$select disconnect_platform_account('instagram')$$, 'not_connected');
select disconnect_platform_account('tiktok');
select status from creator_platform_connections where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok';  -- expect revoked
reset role;
select count(*) as due_after_disconnect_expect_0 from due_for_auto_metrics();

-- ── Reliability score (0025) ──
reset role;
select user_id, reliability_score,
  (select count(*) from submissions s where s.creator_id = cp.user_id and s.status in ('approved','tracking','completed','rejected','flagged')) as reviewed
from creator_profiles cp order by user_id;
do $$ begin
  if exists (select 1 from creator_profiles cp where reliability_score <> case
      when (select count(*) from submissions s where s.creator_id = cp.user_id and s.status in ('approved','tracking','completed','rejected','flagged')) = 0 then 0
      else round(100.0 * ((select count(*) from submissions s where s.creator_id = cp.user_id and s.status in ('approved','tracking','completed') and s.content_state not in ('deleted','private')) + 1)
        / ((select count(*) from submissions s where s.creator_id = cp.user_id and s.status in ('approved','tracking','completed','rejected','flagged')) + 2), 2) end)
  then raise exception 'reliability_score out of sync'; end if;
  if not exists (select 1 from creator_profiles where reliability_score > 0) then raise exception 'reliability never computed'; end if;
end $$;
select 'reliability_ok' as result;

-- ── Admin MFA (0026) ──
reset role; update app_settings set value = 'true'::jsonb where key = 'require_admin_mfa'; set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select set_config('request.jwt.claims', '{"role":"authenticated","aal":"aal1"}', false);
select is_admin() as aal1_admin_expect_false;
select count(*) as aal1_sees_audit_expect_0 from audit_logs;
select pg_temp.expect_error($$select admin_set_creator_status('00000000-0000-0000-0000-0000000000c2','suspended','x')$$, 'forbidden');
select set_config('request.jwt.claims', '{"role":"authenticated","aal":"aal2"}', false);
select is_admin() as aal2_admin_expect_true;
do $$ begin if not public.is_admin() then raise exception 'aal2 admin rejected'; end if;
  if (select count(*) from audit_logs) = 0 then raise exception 'aal2 admin cannot read audit'; end if; end $$;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select is_admin() as creator_aal2_expect_false;
select set_config('request.jwt.claims', '', false);
reset role;
select 'admin_mfa_ok' as result;

-- ── YouTube auto metrics queue (0027) ──
reset role;
select substring('youtube.com/watch/dQw4w9WgXcQ' from '^youtube\.com/watch/([A-Za-z0-9_-]+)$') as yt_id_expect_dQw4w9WgXcQ;
select count(*) >= 0 as yt_queue_runs from due_for_youtube_metrics();
set role authenticated;
select pg_temp.expect_error($$select * from due_for_youtube_metrics()$$, 'permission denied');
reset role;
select 'youtube_queue_ok' as result;

-- ── Meeting booking (0028) ──
reset role;
update app_settings set value = 'false'::jsonb where key = 'require_admin_mfa';
create temp table _slot as
  select ((d + time '10:00') at time zone 'Asia/Jakarta') as s1, ((d + time '10:30') at time zone 'Asia/Jakarta') as s2,
         ((d + time '10:30') at time zone 'Asia/Jakarta') + interval '1 day' as s3, ((d + time '18:00') at time zone 'Asia/Jakarta') as bad
  from (select min(x)::date as d from generate_series(current_date + 2, current_date + 9, interval '1 day') x where extract(isodow from x) between 1 and 3) q;
grant select on _slot to anon, authenticated;
set role anon;
select (request_meeting('Budi Brand', 'Acme Kopi', 'Budi@Acme.id', (select s1 from _slot), '+62 812 3456 7890', 'Launching produk', '10-50jt'))->>'slot' is not null as booked;
select count(*) as taken_expect_1 from meeting_slots_taken();
select pg_temp.expect_error($$select request_meeting('Ani', 'Other Co', 'ani@other.id', (select s1 from _slot))$$, 'meeting_slot_taken');
select pg_temp.expect_error($$select request_meeting('Ani', 'Other Co', 'ani@other.id', (select bad from _slot))$$, 'meeting_slot_invalid');
select pg_temp.expect_error($$select request_meeting('Ani', 'Other Co', 'ani@other.id', now() + interval '1 hour')$$, 'meeting_slot');
select request_meeting('Budi Brand', 'Acme Kopi', 'budi@acme.id', (select s2 from _slot)) is not null as second_ok;
select pg_temp.expect_error($$select request_meeting('Budi Brand', 'Acme Kopi', 'budi@acme.id', (select s3 from _slot))$$, 'meeting_too_many_open');
select pg_temp.expect_error($$select * from meeting_requests$$, 'permission denied');
reset role; set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as creator_sees_expect_0 from meeting_requests;
select pg_temp.expect_error($$select admin_update_meeting((select id from meeting_requests limit 1), 'done')$$, 'forbidden');
reset role;
do $$ declare v uuid; begin
  perform set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-00000000000a', false);
  select id into v from meeting_requests where slot = (select s1 from _slot);
  begin perform admin_update_meeting(v, 'scheduled'); raise exception 'expected meeting_link_required';
  exception when others then if sqlerrm not like 'meeting_link_required%' then raise; end if; end;
  perform admin_update_meeting(v, 'scheduled', 'https://meet.google.com/abc-defg-hij', 'Kickoff');
  if (select status from meeting_requests where id = v) <> 'scheduled' then raise exception 'not scheduled'; end if;
  perform admin_update_meeting(v, 'cancelled');
end $$;
set role anon;
select count(*) as taken_after_cancel_expect_1 from meeting_slots_taken();
reset role;
select 'meeting_booking_ok' as result;

-- ── Brand daily report (0029) ──
reset role;
select send_brand_daily_reports() >= 0 as daily_report_runs;
set role authenticated;
select pg_temp.expect_error($$select send_brand_daily_reports()$$, 'permission denied');
reset role;
select 'brand_reporting_ok' as result;

-- ── Automatic view filtering (0030) ──
reset role;
update app_settings set value = jsonb_set(value, '{enabled}', 'true') where key = 'auto_qualify';   -- off by default since 0035
create temp table _aq as select id, creator_id, platform, qualified_views from submissions where status = 'tracking' order by created_at limit 1;
update creator_profiles set status = 'active' where user_id = (select creator_id from _aq);
update creator_platforms set verified_at = now(), followers = 1000000 where creator_id = (select creator_id from _aq) and platform = (select platform from _aq);
update submissions set content_state = 'live' where id = (select id from _aq);
-- clean growth: +20% over the last snapshot, healthy engagement → qualified automatically at raw views
insert into content_metrics (submission_id, captured_at, views, likes, comments, shares, saves, source)
select id, now(), (select max(views) from content_metrics where submission_id = _aq.id) * 12 / 10, 9000, 400, 300, 100, 'manual' from _aq;
select (auto_qualify_sweep()).qualified >= 1 as auto_qualified_some;
do $$ declare v_raw bigint; v_q bigint; v_by uuid; begin
  select m.views into v_raw from content_metrics m where m.submission_id = (select id from _aq) order by captured_at desc limit 1;
  select qualified_views into v_q from submissions where id = (select id from _aq);
  select computed_by into v_by from performance_snapshots where submission_id = (select id from _aq) order by created_at desc limit 1;
  if v_q <> v_raw then raise exception 'auto qualify expected % got %', v_raw, v_q; end if;
  if v_by is not null then raise exception 'auto snapshot should have computed_by null'; end if;
end $$;
-- suspicious: 20× jump within an hour and almost no engagement → held with reasons, nothing paid
insert into content_metrics (submission_id, captured_at, views, likes, comments, shares, saves, source)
select id, now() + interval '1 hour', (select views from content_metrics where submission_id = _aq.id order by captured_at desc limit 1) * 20, 10, 0, 0, 0, 'manual' from _aq;
select (auto_qualify_sweep()).held >= 1 as held_some;
select auto_hold_reason from submissions where id = (select id from _aq);
do $$ begin
  if (select auto_hold_reason from submissions where id = (select id from _aq)) not like '%naik%' then raise exception 'jump not detected'; end if;
  if (select auto_hold_reason from submissions where id = (select id from _aq)) not like '%engagement rendah%' then raise exception 'engagement not detected'; end if;
  if (select auto_held from admin_queue_counts) < 1 then raise exception 'held count missing'; end if;
end $$;
-- a held clip is not re-examined until a new metric arrives; switching the feature off stops the sweep
select (auto_qualify_sweep()).held = 0 as not_rechecked;
update app_settings set value = jsonb_set(value, '{enabled}', 'false') where key = 'auto_qualify';
select (auto_qualify_sweep()).qualified = 0 as off_does_nothing;
update app_settings set value = jsonb_set(value, '{enabled}', 'true') where key = 'auto_qualify';
set role authenticated;
select pg_temp.expect_error($$select auto_qualify_sweep()$$, 'permission denied');
reset role;
select 'auto_qualify_ok' as result;

-- ── TikTok connect (0031) ──
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select oauth_complete_tiktok(auth.uid(),'pu123','kingclips',100,'a','r',86400,array['video.list'])$$, 'permission denied');
select pg_temp.expect_error($$select * from due_for_tiktok_metrics()$$, 'permission denied');
select pg_temp.expect_error($$select * from oauth_states$$, 'permission denied');
reset role;
-- another creator logging in with an account already registered to c1 is refused
select pg_temp.expect_error($$select oauth_complete_tiktok('00000000-0000-0000-0000-0000000000c2','pu999','KingClips',5,'a','r',86400,null)$$, 'tiktok_account_taken');
-- the owner logging in: connection back to connected, account verified, followers stored
update creator_platforms set verified_at = null where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok';
select handle, followers, verified_at is not null as verified_expect_t
  from oauth_complete_tiktok('00000000-0000-0000-0000-0000000000c1','pu123','@KingClips',4321,'a','r',86400,array['video.list']);
do $$ begin
  if (select status from creator_platform_connections where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok') <> 'connected'
    then raise exception 'connection not restored'; end if;
  if (select count(*) from creator_platforms where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok') <> 1
    then raise exception 'duplicate tiktok row'; end if;
  if not exists (select 1 from notifications where user_id = '00000000-0000-0000-0000-0000000000c1' and title = 'Akun TikTok terverifikasi')
    then raise exception 'no notification'; end if;
end $$;
-- a different open_id already connected elsewhere is refused even under a new username
select pg_temp.expect_error($$select oauth_complete_tiktok('00000000-0000-0000-0000-0000000000c2','pu123','another_name',5,'a','r',86400,null)$$, 'tiktok_account_taken');
-- queue: c1's tracking TikTok clip with a video id, once its cooldown has passed
update submissions set last_metrics_at = now() - interval '4 hours' where id = :'sub_id';
select video_id from due_for_tiktok_metrics() where submission_id = :'sub_id';   -- expect 7412
do $$ begin
  if not exists (select 1 from due_for_tiktok_metrics() where video_id = '7412') then raise exception 'tiktok queue missed clip'; end if;
end $$;
select 'tiktok_connect_ok' as result;

-- ── Admin connections (0032) ──
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select * from admin_platform_connections()$$, 'forbidden');
select pg_temp.expect_error($$select admin_disconnect_platform(gen_random_uuid(), 'x')$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select platform, handle, status, verified as verified_expect_t, tracked >= 1 as tracked_expect_t
  from admin_platform_connections(null, 'kingclips');
select pg_temp.expect_error($$select admin_disconnect_platform((select id from admin_platform_connections(null,'kingclips') limit 1), '  ')$$, 'reason_required');
select admin_disconnect_platform((select id from admin_platform_connections(null, 'kingclips') limit 1), 'Akun dipakai bersama', true);
select pg_temp.expect_error($$select admin_disconnect_platform((select id from admin_platform_connections(null,'kingclips') limit 1), 'lagi')$$, 'already_disconnected');
reset role;
do $$ begin
  if (select status from creator_platform_connections where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok') <> 'revoked'
    then raise exception 'not revoked'; end if;
  if exists (select 1 from creator_platforms where creator_id = '00000000-0000-0000-0000-0000000000c1' and platform = 'tiktok' and verified_at is not null)
    then raise exception 'still verified'; end if;
  if not exists (select 1 from notifications where user_id = '00000000-0000-0000-0000-0000000000c1' and type = 'platform_disconnected')
    then raise exception 'creator not told'; end if;
  if not exists (select 1 from audit_logs where action = 'admin.platform_disconnected') then raise exception 'no audit'; end if;
  if exists (select 1 from due_for_tiktok_metrics() where video_id = '7412') then raise exception 'revoked still queued'; end if;
end $$;
select 'admin_connections_ok' as result;

-- ── Instagram connect (0033) ──
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select pg_temp.expect_error($$select oauth_complete_instagram(auth.uid(),'ig1','c2.ig',10,'a',5184000,null)$$, 'permission denied');
select pg_temp.expect_error($$select oauth_complete_account(auth.uid(),'instagram','ig1','c2.ig',10,'a',null,5184000,null)$$, 'permission denied');
select pg_temp.expect_error($$select * from due_for_instagram_metrics()$$, 'permission denied');
reset role;
select handle, profile_url, followers, verified_at is not null as verified_expect_t
  from oauth_complete_instagram('00000000-0000-0000-0000-0000000000c2', 'ig1', '@C2.IG', 5400, 'tok', 5184000, array['instagram_business_basic']);
select pg_temp.expect_error($$select oauth_complete_instagram('00000000-0000-0000-0000-0000000000c1','ig9','c2.ig',1,'t',5184000,null)$$, 'instagram_account_taken');
select pg_temp.expect_error($$select oauth_complete_instagram('00000000-0000-0000-0000-0000000000c1','ig1','other.name',1,'t',5184000,null)$$, 'instagram_account_taken');
do $$ begin
  if (select profile_url from creator_platforms where creator_id = '00000000-0000-0000-0000-0000000000c2' and platform = 'instagram') <> 'https://www.instagram.com/c2.ig'
    then raise exception 'instagram profile url'; end if;
  if not exists (select 1 from notifications where user_id = '00000000-0000-0000-0000-0000000000c2' and title = 'Akun Instagram terverifikasi')
    then raise exception 'instagram notification'; end if;
  if (select status from creator_platform_connections where creator_id = '00000000-0000-0000-0000-0000000000c2' and platform = 'instagram') <> 'connected'
    then raise exception 'instagram not connected'; end if;
end $$;
select substring('instagram.com/reel/AbC_123' from '^instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]+)') as shortcode_expect_AbC_123;
select count(*) >= 0 as ig_queue_runs from due_for_instagram_metrics();
select 'instagram_connect_ok' as result;

-- ── Withdrawal fee by tier (0034) ──
reset role;
select withdrawal_fee_pct('new') as new_5, withdrawal_fee_pct('rising') as rising_4, withdrawal_fee_pct('verified') as verified_3,
       withdrawal_fee_pct('proven') as proven_2, withdrawal_fee_pct('elite') as elite_0;
do $$ declare p public.payout_requests; begin
  select * into p from payout_requests where status = 'paid' order by created_at limit 1;
  if p.fee_tier is null then raise exception 'fee tier not recorded'; end if;
  if p.fee <> 5000 or p.fee_pct <> 0 then raise exception 'flat transfer fee expected, got % (% pct)', p.fee, p.fee_pct; end if;
  if p.net_amount <> p.amount + p.bonus - p.fee then raise exception 'net mismatch'; end if;
  if p.bonus <> round(p.amount * tier_bonus_pct(p.fee_tier) / 100) or p.bonus_pct <> tier_bonus_pct(p.fee_tier) then raise exception 'bonus % pct % tier %', p.bonus, p.bonus_pct, p.fee_tier; end if;
  if tier_bonus_pct('elite') <= tier_bonus_pct('new') then raise exception 'higher tier should earn more'; end if;
  if (select paid from campaigns where id = '20000000-0000-0000-0000-000000000001') <> 600000 then raise exception 'bonus must not touch the campaign budget'; end if;
end $$;
select amount, fee, fee_pct, net_amount from admin_payouts limit 1;
select 'withdrawal_fee_ok' as result;

-- ── Campaign banner (0036) ──
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select admin_set_campaign_banner('20000000-0000-0000-0000-000000000001', 'https://x.supabase.co/b.jpg')$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error($$select admin_set_campaign_banner('20000000-0000-0000-0000-000000000001', 'http://insecure/b.jpg')$$, 'invalid_banner_url');
select banner_url from admin_set_campaign_banner('20000000-0000-0000-0000-000000000001', 'https://x.supabase.co/storage/v1/object/public/campaign-banners/b.jpg');
reset role;
do $$ begin
  if (select banner_url from campaigns where id = '20000000-0000-0000-0000-000000000001') is null then raise exception 'banner not saved'; end if;
end $$;
select count(*) >= 0 as public_list_has_banner_column from public_campaigns() where banner_url is not null or banner_url is null;
select 'campaign_banner_ok' as result;

-- ── Bio code verification (0039) ──
reset role;
insert into creator_platforms (creator_id, platform, handle) values ('00000000-0000-0000-0000-0000000000c2', 'instagram', 'bio.test.ig');
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select (bio_code_issue((select id from creator_platforms where handle = 'bio.test.ig')))->>'code' ~ '^TAPP-[A-Z2-9]{6}$' as code_ok;
select (bio_code_issue((select id from creator_platforms where handle = 'bio.test.ig')))->>'code' = (select bio_code from creator_platforms where handle = 'bio.test.ig') as reused;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select bio_code_issue((select id from creator_platforms where handle = 'bio.test.ig'))$$, 'platform_not_found');
reset role;
select bio_code_result((select id from creator_platforms where handle = 'bio.test.ig'), 'unreadable', 'blocked');
select count(*) = 1 as queued from admin_bio_reviews where handle = 'bio.test.ig';
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error($$select admin_review_bio((select id from creator_platforms where handle = 'bio.test.ig'), false)$$, 'reason_required');
select admin_review_bio((select id from creator_platforms where handle = 'bio.test.ig'), true);
reset role;
do $$ begin
  if (select verified_at from creator_platforms where handle = 'bio.test.ig') is null then raise exception 'bio verify failed'; end if;
  if (select bio_status from creator_platforms where handle = 'bio.test.ig') <> 'verified' then raise exception 'bio status'; end if;
end $$;
select 'bio_code_ok' as result;

-- ── Campaign participation on cards (0040) ──
reset role;
do $$ declare r record; begin
  select * into r from campaign_participation(array['20000000-0000-0000-0000-000000000001'::uuid]);
  if r.creators_joined <> (select count(*) from campaign_creators where campaign_id = '20000000-0000-0000-0000-000000000001' and status = 'joined') then raise exception 'joined count'; end if;
  if r.creators_joined > 0 and coalesce(array_length(r.initials, 1), 0) = 0 then raise exception 'initials missing'; end if;
end $$;
set role anon;
select count(*) >= 0 as anon_reads_participation from campaign_participation(array['20000000-0000-0000-0000-000000000001'::uuid]);
select count(*) >= 0 as anon_public_list from public_campaigns() where creators_joined >= 0;
reset role;
select private.initials('Rani Putri', 'rani') = 'RP' and private.initials(null, 'budi.s') = 'BU' as initials_ok;
select 'participation_ok' as result;

-- ── Automatic submission check (0041) ──
reset role;
insert into submission_checks (submission_id, status, author, views)
select id, 'ok', 'rani', 12345 from submissions where creator_id = '00000000-0000-0000-0000-0000000000c1' order by created_at limit 1;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) = 1 as owner_sees_check from submission_checks;
select pg_temp.expect_error($$insert into submission_checks (submission_id, status) select id, 'ok' from submissions limit 1$$, 'permission denied');
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) = 0 as other_creator_sees_nothing from submission_checks;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select count(*) = 1 as admin_sees_check from submission_checks;
reset role;
select 'submission_check_ok' as result;

-- ── Views history + sweep selection (0042) ──
reset role;
insert into submission_check_log (submission_id, status, views, likes)
select submission_id, 'ok', 12345, 400 from submission_checks limit 1;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) = 1 as owner_sees_log from submission_check_log;
select pg_temp.expect_error($$select due_submission_checks(5)$$, 'permission denied');
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) = 0 as other_sees_no_log from submission_check_log;
reset role;
select count(*) >= 0 as due_list_runs from due_submission_checks(5);
select 'check_log_ok' as result;

-- ── Campaign hashtag reach (0043) ──
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select hashtag = 'TAPPKopiSenja' as hashtag_saved from admin_set_campaign_hashtag('20000000-0000-0000-0000-000000000001', ' #TAPPKopiSenja ');
select pg_temp.expect_error($$select admin_set_campaign_hashtag('20000000-0000-0000-0000-000000000001', 'bad-tag!')$$, 'invalid_hashtag');
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select admin_set_campaign_hashtag('20000000-0000-0000-0000-000000000001', 'x1')$$, '');
reset role;
insert into campaign_hashtag_stats (campaign_id, hashtag, video_count, view_count) values ('20000000-0000-0000-0000-000000000001', 'TAPPKopiSenja', 12, 34000);
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select count(*) = 1 as brand_sees_hashtag from campaign_hashtag_stats;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) = 0 as creator_sees_no_hashtag from campaign_hashtag_stats;
reset role;
select 'hashtag_ok' as result;

-- ── Raw views from automatic checks (0044) ──
reset role;
do $$ declare v_sub uuid; v_before bigint; v_after bigint; v_status public.submission_status; begin
  select id, status into v_sub, v_status from submissions where status not in ('rejected', 'needs_changes') order by created_at limit 1;
  select count(*) into v_before from content_metrics where submission_id = v_sub;
  perform record_check_metrics(v_sub, 77777, 900, 40, 10);
  select count(*) into v_after from content_metrics where submission_id = v_sub;
  if v_after <> v_before + 1 then raise exception 'check metric not stored'; end if;
  if not exists (select 1 from content_metrics where submission_id = v_sub and views = 77777 and source = 'api') then raise exception 'wrong views'; end if;
  if (select status from submissions where id = v_sub) <> v_status then raise exception 'status changed'; end if;
end $$;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select record_check_metrics(gen_random_uuid(), 1, 0, 0, 0)$$, 'permission denied');
reset role;
select 'raw_from_checks_ok' as result;

-- ── Brand price vs creator rate (0045) ──
reset role;
update app_settings set value = '70'::jsonb where key = 'creator_share_pct';
update app_settings set value = '18'::jsonb where key = 'budget_fee_pct';
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select id as priced_id from upsert_campaign_draft(null, jsonb_build_object(
  'brand_id','10000000-0000-0000-0000-000000000001','title','Priced','cpm',1500,'budget',1000000,'platforms',jsonb_build_array('tiktok'))) \gset
do $$ declare a record; begin
  select * into a from admin_campaigns where title = 'Priced';
  if a.brand_cpm <> 1500 or a.cpm <> 1050 or a.creator_share_pct <> 70 then raise exception 'creator rate should be 70%%: % / %', a.cpm, a.brand_cpm; end if;
  -- 18% platform fee off the budget, then the 70% creator share: 1.000.000 × 82% × 70% = 574.000
  if a.brand_budget <> 1000000 or a.budget <> 574000 or a.budget_fee_pct <> 18 then raise exception 'creator budget wrong: % (fee %)', a.budget, a.budget_fee_pct; end if;
  if private.brand_amount(574000, private.spend_share(70, 18)) <> 1000000 then raise exception 'full creator pool should equal the brand budget'; end if;
end $$;
select cpm from upsert_campaign_draft(:'priced_id', jsonb_build_object('title','Priced','cpm',2000,'budget',1000000,'creator_share_pct',100)); -- admin override
select cpm as override_expect_2000 from campaigns where id = :'priced_id';
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as creator_reads_pricing_expect_0 from campaign_pricing;
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select count(*) as brand_reads_pricing_expect_0 from campaign_pricing;
do $$ begin if (select count(*) from campaign_pricing) <> 0 then raise exception 'brand must not read the margin split'; end if; end $$;
reset role;
select private.brand_amount(1050, 70) as brand_money_expect_1500;
select 'brand_pricing_ok' as result;

-- ── Growth (0048): referral, deadline reminders, push subscriptions ──
reset role;
insert into auth.users (id, email, email_confirmed_at, raw_user_meta_data) values
 ('00000000-0000-0000-0000-0000000000c3','c3@x.id', now(), '{"full_name":"Creator Three"}');
insert into creator_profiles (user_id, status) values ('00000000-0000-0000-0000-0000000000c3', 'active') on conflict (user_id) do update set status = 'active';
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select my_referral() ->> 'code' as ref_code \gset
do $$ begin if (select my_referral() ->> 'code') !~ '^[A-Z0-9]{7}$' then raise exception 'referral code format'; end if; end $$;
select claim_referral(:'ref_code') as self_claim_expect_f;
select pg_temp.act('00000000-0000-0000-0000-0000000000c3');
select claim_referral('NOPE123') as bad_code_expect_f;
select claim_referral(:'ref_code') as claim_expect_t;
select claim_referral(:'ref_code') as second_claim_expect_f;
do $$ begin if (select count(*) from referrals) <> 1 then raise exception 'claim should work'; end if; end $$;
reset role;
insert into payout_requests (id, creator_id, amount, fee, idempotency_key, payout_method)
values ('30000000-0000-0000-0000-0000000000c3', '00000000-0000-0000-0000-0000000000c3', 150000, 37000, gen_random_uuid(),
        '{"kind":"ewallet","provider":"GoPay","account_name":"C3","account_number":"0812"}');
update payout_requests set status = 'paid', processed_reference = 'T-1', paid_at = now() where id = '30000000-0000-0000-0000-0000000000c3';
-- 0072: a paid first withdrawal alone is not enough; the referee also needs 3 accepted clips
do $$ begin if exists (select 1 from referral_rewards) then raise exception 'reward before 3 accepted clips'; end if; end $$;
insert into campaign_creators (campaign_id, creator_id, status, joined_at)
values ('20000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000c3', 'joined', now() - interval '2 days');
insert into submissions (campaign_id, creator_id, membership_id, platform, post_url, normalized_url, published_at)
select '20000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-0000000000c3',
  (select id from campaign_creators where creator_id = '00000000-0000-0000-0000-0000000000c3' limit 1), 'tiktok',
  'https://www.tiktok.com/@c3/video/' || g, 'tiktok.com/@c3/video/' || g, now() - interval '1 day'
from generate_series(1, 3) g;
update submissions set status = 'approved' where creator_id = '00000000-0000-0000-0000-0000000000c3';
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
do $$ declare r jsonb := my_referral(); begin
  if (r->>'invited')::int <> 1 or (r->>'available')::bigint <> 20000 then raise exception 'referral reward missing: %', r; end if;
end $$;
select count(*) as c3_rows_visible_expect_1 from referral_rewards;
select pg_temp.act('00000000-0000-0000-0000-0000000000c3');
do $$ begin if (select count(*) from referral_rewards) <> 0 then raise exception 'referee must not see rewards'; end if; end $$;

select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select pg_temp.expect_error($$select send_deadline_reminders()$$,'permission denied');

-- push subscriptions: own rows only
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select save_push_subscription('https://push.example/abc', 'p', 'a', 'test');
select count(*) as own_subs_expect_1 from push_subscriptions;
select pg_temp.act('00000000-0000-0000-0000-0000000000c3');
do $$ begin if (select count(*) from push_subscriptions) <> 0 then raise exception 'push subs leak'; end if; end $$;
reset role;
select send_deadline_reminders() >= 0 as reminders_ok;
select 'growth_ok' as result;

-- ── 0049: approving credits immediately → campaign budget cut at approval ──
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select id as appr_sub, campaign_id as appr_camp, status as appr_status from submissions where status in ('pending_review','flagged') order by created_at limit 1 \gset
select earned as earned_before from admin_campaigns where id = :'appr_camp' \gset
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error(format($$select admin_approve_submission(%L, 50000)$$, :'appr_sub'),'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error(format($$select admin_approve_submission(%L, -1)$$, :'appr_sub'),'invalid_views');
select status as approved_status from admin_approve_submission(:'appr_sub', 50000);
select s.earned as clip_earned, a.earned - :earned_before as campaign_delta, a.remaining = greatest(a.budget - a.earned, 0) as remaining_ok
from submissions s join admin_campaigns a on a.id = s.campaign_id where s.id = :'appr_sub';
do $$ begin
  if exists (select 1 from submissions s join admin_campaigns c on c.id = s.campaign_id
             where s.id = (select id from submissions where status = 'completed' order by updated_at desc limit 1)
               and s.earned > 0 and c.earned < s.earned) then raise exception 'campaign earned not updated'; end if;
end $$;
reset role;
select 'approve_credit_ok' as result;

-- ── 0050: profile city ──
select count(*) = 0 as boards_dropped from pg_proc where proname like '%leaderboard%';
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
update profiles set city = 'Surabaya' where id = auth.uid();
select pg_temp.expect_error($$update profiles set city = 'x' where id = auth.uid()$$, 'new row');
reset role;
select 'city_ok' as result;

-- ── 0059: rank requirements (views + approved clips + approval rate) ──
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select q->>'tier' as tier, q->>'approved' as approved, q->>'approval_pct' as approval_pct, q->'requirements' is not null as has_req from my_tier_progress() q;
do $$ begin
  if (select value from app_settings where key = 'tier_requirements') is null then raise exception 'requirements not readable'; end if;
end $$;
reset role;
do $$ declare c uuid := '00000000-0000-0000-0000-0000000000c1'; q record; begin
  select * into q from public.creator_quality(c);
  if public.tier_for_creator(c)::text <> (select tier::text from creator_profiles where user_id = c) then raise exception 'stored tier stale'; end if;
  -- the bars: below 150k views is always new; elite needs 60 approved clips
  if public.lifetime_qualified_views(c) < 10000000 and public.tier_for_creator(c) = 'elite' then raise exception 'elite without views'; end if;
  if q.approved < 3 and public.tier_for_creator(c) <> 'new' then raise exception 'rank without approved clips'; end if;
end $$;
select 'rank_ok' as result;

-- ── 0053: creators see budget left as a percentage only ──
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select earned from campaigns$$, 'permission denied');
select count(*) as creator_sees_admin_campaigns_expect_0 from admin_campaigns;
do $$ declare r jsonb := get_campaign('20000000-0000-0000-0000-000000000001'); begin
  if (r->>'budget')::int <> 100 or (r->>'remaining')::int not between 0 and 100 then raise exception 'get_campaign must report percent only: %', r; end if;
end $$;
reset role;
select 'money_hidden_ok' as result;

-- ── 0065 · videos per creator cap ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select admin_set_submission_cap('20000000-0000-0000-0000-000000000001', 1);
select (get_campaign('20000000-0000-0000-0000-000000000001')->>'max_submissions_per_creator') as cap_expect_1;
reset role;
do $$ begin
  begin
    insert into submissions (campaign_id, creator_id, membership_id, platform, post_url, normalized_url, published_at)
    select campaign_id, creator_id, membership_id, platform, post_url || '?cap', normalized_url || '?cap', published_at
    from submissions where campaign_id = '20000000-0000-0000-0000-000000000001' and status <> 'rejected' limit 1;
    raise exception 'cap not enforced';
  exception when others then if sqlerrm <> 'submission_limit_reached' then raise; end if;
  end;
end $$;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select admin_set_submission_cap('20000000-0000-0000-0000-000000000001', 0);
reset role;
select 'submission_cap_ok' as result;

-- ── 0066 · blacklist, withdrawal cap ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select kind, value from admin_blocklist_add('account', '0812-0000-9999', 'test') ;
select kind, value from admin_blocklist_add('email', '  Cheat@Example.com ', 'test');
reset role;
do $$ begin
  begin insert into auth.users (id, email) values (gen_random_uuid(), 'cheat@example.com'); raise exception 'blocked signup allowed';
  exception when others then if sqlerrm <> 'identity_blocked' then raise; end if; end;
  begin insert into creator_payout_methods (creator_id, kind, provider, account_name, account_number)
        values ('00000000-0000-0000-0000-0000000000c1', 'ewallet', 'DANA', 'X', '081200009999'); raise exception 'blocked account allowed';
  exception when others then if sqlerrm <> 'identity_blocked' then raise; end if; end;
end $$;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select admin_blocklist_remove((select id from blocklist where kind = 'account'), 'appeal ok');
select count(*) as blocklist_left_expect_1 from blocklist;
select pg_temp.expect_error($$select admin_blacklist_creator('00000000-0000-0000-0000-0000000000c1', ' ')$$, 'reason_required');
reset role;
select (value->>'new')::bigint as cap_new_expect_5000000 from app_settings where key = 'max_payout_idr';
select 'blacklist_ok' as result;

-- ── 0068 · ledger, refund, finance recap, payout reminder ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select kind, amount, fee_pct, fee, net, invoice_no like 'INV-TAPP-%' as inv_ok
from admin_record_deposit((select brand_id from campaigns where id = '20000000-0000-0000-0000-000000000001'),
  '20000000-0000-0000-0000-000000000001', 10000000, 'BCA 123', null);
select pg_temp.expect_error($$select admin_record_deposit((select id from brands limit 1), null, 0, null, null)$$, 'amount_required');
do $$ declare v jsonb := admin_refund_preview('20000000-0000-0000-0000-000000000001'); begin
  if (v->>'base')::bigint <> floor((v->>'unspent_deposit')::bigint * (100 - (select budget_fee_pct from campaign_pricing where campaign_id = '20000000-0000-0000-0000-000000000001')) / 100)
     or (v->>'net')::bigint + (v->>'fee')::bigint <> (v->>'base')::bigint then raise exception 'refund math: %', v; end if;
end $$;
select count(*) > 0 as recap_rows from admin_finance_monthly(3);
do $$ declare r record; begin
  select * into r from admin_finance_monthly(1);
  if r.deposits < 10000000 or r.service_fees <> (select sum(fee) from brand_ledger where kind = 'deposit') then raise exception 'recap missing deposit: %', r; end if;
  if r.creator_fees < 0 or r.creator_gross <> r.creator_net + r.creator_fees then raise exception 'recap missing creator fee: %', r; end if;
end $$;
-- refund closes the campaign and leaves no budget
update submissions set status = 'rejected' where campaign_id = '20000000-0000-0000-0000-000000000001' and status in ('pending_review', 'flagged');
select (admin_adjust_campaign_budget('20000000-0000-0000-0000-000000000001', (select brand_budget from campaign_pricing where campaign_id = '20000000-0000-0000-0000-000000000001') + 5000000, false, 'top up')).id is not null as topped_up;
do $$ declare l brand_ledger; c campaigns; begin
  l := admin_refund_campaign('20000000-0000-0000-0000-000000000001', false, 'BCA 123', 'test');
  select * into c from campaigns where id = '20000000-0000-0000-0000-000000000001';
  if l.kind <> 'refund' or l.invoice_no not like 'RF-TAPP-%' or c.status <> 'completed' or c.budget < c.earned
     or (select remaining from admin_campaigns where id = c.id) > 1 then raise exception 'refund state: % %', l, c; end if;
end $$;
select pg_temp.expect_error($$select admin_refund_campaign('20000000-0000-0000-0000-000000000001', false, null, null)$$, 'already_refunded');
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as creator_sees_ledger_expect_0 from brand_ledger;
select pg_temp.expect_error($$select admin_finance_monthly(1)$$, 'forbidden');
reset role;
update payout_requests set created_at = now() - interval '30 hours', status = 'requested' where id = (select id from payout_requests limit 1);
select private.payout_overdue_sweep() >= 1 as overdue_flagged, private.payout_overdue_sweep() as second_run_expect_0;
select private.uptime_sweep();
select 'finance_ok' as result;

-- ── 0069/0070 · monthly subscriptions: Rp1.500 / 1.000 views guaranteed, +20% bonus views ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select id as sub_camp from upsert_campaign_draft(null, jsonb_build_object(
  'brand_id','10000000-0000-0000-0000-000000000001','title','Langganan Starter','category','other','content_type','clipping',
  'cpm',1000,'budget',1000000,'platforms',jsonb_build_array('tiktok'))) \gset
select pg_temp.expect_error(format($$select admin_create_subscription(%L, gen_random_uuid())$$, :'sub_camp'), 'plan_not_found');
select id as sub_id from admin_create_subscription(:'sub_camp', (select id from subscription_plans where name = 'Starter')) \gset
select pg_temp.expect_error(format($$select admin_create_subscription(%L, (select id from subscription_plans where name = 'Starter'))$$, :'sub_camp'), 'already_subscribed');
do $$ declare c campaigns; pr campaign_pricing; begin
  select * into c from campaigns where title = 'Langganan Starter';
  select * into pr from campaign_pricing where campaign_id = c.id;
  if pr.brand_cpm <> 1025 or c.cpm <> 984 or pr.brand_budget <> 500000 or c.budget <> 393600 then raise exception 'subscription pricing: % %', pr, c; end if;
end $$;
select invoice_no like 'INV-TAPP-%' as inv1 from admin_subscription_payment(:'sub_id', 'BCA 1', null);
select invoice_no like 'INV-TAPP-%' as inv2 from admin_subscription_payment(:'sub_id', 'BCA 2', null);
do $$ declare s brand_subscriptions; g jsonb; pr campaign_pricing; p2 subscription_periods; begin
  select * into s from brand_subscriptions where plan_name = 'Starter';
  select * into pr from campaign_pricing where campaign_id = s.campaign_id;
  select * into p2 from subscription_periods where subscription_id = s.id and seq = 2;
  g := (select progress from admin_subscriptions_list() where id = s.id);
  if s.status <> 'active' or pr.brand_budget <> 1000000 or (g->>'target_total')::bigint <> 800000
     or p2.period_start <> (select period_end from subscription_periods where subscription_id = s.id and seq = 1)
     or s.next_bill_at <> p2.period_end then raise exception 'subscription periods: % % %', s, g, p2; end if;
end $$;
reset role;
update campaigns set status = 'active', earned = 200000 where id = :'sub_camp';
select private.subscription_sweep() >= 0 as sweep_ok;
-- guarantee: period 1 started 61 days ago with no views delivered → refunded without fee
update subscription_periods set period_start = period_start - 61 where subscription_id = :'sub_id' and seq = 1;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
do $$ declare v jsonb := admin_subscription_cancel_preview((select id from brand_subscriptions where plan_name = 'Starter')); begin
  if (v->>'breach_views')::bigint <> 400000 or (v->>'breach_refund')::bigint <= 0
     or (v->>'net')::bigint <> (v->>'breach_refund')::bigint + (v->>'rest_base')::bigint - (v->>'fee')::bigint then raise exception 'cancel preview: %', v; end if;
end $$;
do $$ declare v jsonb := admin_cancel_subscription((select id from brand_subscriptions where plan_name = 'Starter'), 'BCA refund', null); begin
  if (select status from brand_subscriptions where plan_name = 'Starter') <> 'cancelled'
     or (select status from campaigns where title = 'Langganan Starter') <> 'completed'
     or (v->'ledger'->>'kind') <> 'refund' then raise exception 'cancel: %', v; end if;
end $$;
select pg_temp.expect_error(format($$select admin_subscription_payment(%L, null, null)$$, :'sub_id'), 'subscription_cancelled');
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select * from admin_subscriptions_list()$$, 'forbidden');
select count(*) as creator_sees_subs_expect_0 from brand_subscriptions;
reset role;
select 'subscriptions_ok' as result;

-- ── 0071 · payment account, challenges, monthly recap ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select admin_set_payment_account('BCA', '1234567890', 'PT TAPP') ->> 'bank' as bank_expect_bca;
select pg_temp.expect_error($$select admin_set_payment_account('BCA', ' ', 'x')$$, 'payment_account_required');
select jsonb_array_length(private.default_prizes(1000000)) as prizes_expect_10,
  (select sum(x::bigint) from jsonb_array_elements_text(private.default_prizes(1000000)) x) as pool_expect_1000000;
select id as chal_id from upsert_campaign_draft(null, jsonb_build_object(
  'brand_id','10000000-0000-0000-0000-000000000001','title','Challenge Mingguan','category','other','content_type','clipping',
  'cpm',1000,'budget',1000000,'platforms',jsonb_build_array('tiktok'))) \gset
select content_type, budget as budget_expect_1000000, jsonb_array_length(challenge_prizes) as n
from admin_set_challenge(:'chal_id', 1000000);
select pg_temp.expect_error(format($$select admin_set_challenge(%L, 1000, '[500,400]'::jsonb)$$, :'chal_id'), 'amount_required');
reset role;
set role authenticated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select admin_payment_account()$$, 'forbidden');
select (my_monthly_recap(date_trunc('month', now())::date)) ? 'views' as recap_has_views;
select count(*) as challenge_info_rows from challenge_info(array[:'chal_id']::uuid[]);
reset role;
-- settle on an existing campaign with accepted clips: winners get prize earnings, once
update campaigns set content_type = 'challenge', challenge_prizes = '[600, 400]'::jsonb, budget_override = true
where id = '20000000-0000-0000-0000-000000000001';
do $$ declare n int; e bigint; begin
  n := private.settle_challenge('20000000-0000-0000-0000-000000000001', null);
  select coalesce(sum(amount), 0) into e from earnings where campaign_id = '20000000-0000-0000-0000-000000000001' and cpm = 0;
  if n < 1 or e not in (600, 1000) or (select challenge_settled_at from campaigns where id = '20000000-0000-0000-0000-000000000001') is null then
    raise exception 'settle: n=% prizes=%', n, e; end if;
  begin perform private.settle_challenge('20000000-0000-0000-0000-000000000001', null); raise exception 'settled twice';
  exception when others then if sqlerrm <> 'challenge_already_settled' then raise; end if; end;
end $$;
select private.recap_announce() >= 0 as recap_ok, private.challenge_sweep() >= 0 as sweep_ok;
select 'challenge_recap_ok' as result;

-- ── 0072 · fraud checks ──
select private.names_match('RANI PUTRI', 'Rani Putri') as same_case, private.names_match('Rani P.', 'Rani Putri Lestari') as initial_ok,
  private.names_match('Bpk. Budi Santoso, S.Kom', 'budi santoso') as titles_ok, not private.names_match('Andi Wijaya', 'Rani Putri') as different_flagged;
do $$ declare e earnings; begin
  -- a held earning on a flagged clip stays held after its hold date
  select * into e from earnings where status = 'pending' limit 1;
  if e.id is null then
    select * into e from earnings where status = 'available' and payout_request_id is null limit 1;
    update earnings set status = 'pending' where id = e.id;
  end if;
  update earnings set available_at = now() - interval '1 day' where id = e.id;
  update submissions set status = 'flagged', review_reason = 'tes: postingan dihapus' where id = e.submission_id;
  perform release_matured_earnings(e.creator_id);
  if (select status from earnings where id = e.id) <> 'pending' then raise exception 'flagged clip earning released'; end if;
  update submissions set status = 'completed' where id = e.submission_id;
  perform release_matured_earnings(e.creator_id);
  if (select status from earnings where id = e.id) <> 'available' then raise exception 'cleared clip earning not released'; end if;
end $$;
do $$ declare s submissions; v boolean; begin
  select * into s from submissions where membership_id is not null limit 1;
  insert into submission_checks (submission_id, status, posted_at) values (s.id, 'ok', now() - interval '400 days')
  on conflict (submission_id) do update set posted_at = excluded.posted_at;
  select posted_before_join into v from submission_checks where submission_id = s.id;
  if not v then raise exception 'posted before join not marked'; end if;
  update submission_checks set posted_at = now() where submission_id = s.id;
  select posted_before_join into v from submission_checks where submission_id = s.id;
  if v then raise exception 'recent post wrongly marked'; end if;
end $$;
select (value->>'enabled')::boolean as auto_filter_on from app_settings where key = 'auto_qualify';
select count(*) >= 0 as payouts_view_ok from admin_payouts where name_mismatch or not name_mismatch;
select 'fraud_checks_ok' as result;

-- ── 0074 · view patterns, forfeit ──
do $$ declare s submissions; m content_metrics; t timestamptz := now() + interval '30 days'; f text[]; begin
  select * into s from submissions order by created_at limit 1;
  insert into content_metrics (submission_id, captured_at, views, likes, comments) values
    (s.id, t, 1000, 50, 5), (s.id, t + interval '4 days', 1200, 60, 6);
  insert into content_metrics (submission_id, captured_at, views, likes, comments) values (s.id, t + interval '4 days 12 hours', 5000, 250, 25)
  returning * into m;
  f := private.view_pattern_flags(s, m);
  if not exists (select 1 from unnest(f) x where x like 'lonjakan setelah sepi%') then raise exception 'late surge missed: %', f; end if;
  m.likes := 3000; m.comments := 0;
  f := private.view_pattern_flags(s, m);
  if not exists (select 1 from unnest(f) x where x like 'likes tidak wajar%') then raise exception 'like ratio missed: %', f; end if;
  if not exists (select 1 from unnest(f) x where x like 'banyak likes%') then raise exception 'no-comment likes missed: %', f; end if;
  m.views := 800; m.likes := 40; m.comments := 4;
  f := private.view_pattern_flags(s, m);
  if not exists (select 1 from unnest(f) x where x like 'views turun dari puncak%') then raise exception 'peak drop missed: %', f; end if;
  if private.auto_qualify_hold(s, m) not like '%views turun dari puncak%' then raise exception 'hold does not include patterns'; end if;
end $$;
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error($$select admin_forfeit_submission('00000000-0000-0000-0000-000000000000', ' ')$$, 'reason_required');
do $$ declare s submissions; r submissions; c0 bigint; c1 bigint; begin
  select * into s from submissions where earned > 0 and status <> 'rejected' order by earned desc limit 1;
  if s.id is null then raise exception 'no earning clip to forfeit'; end if;
  select earned into c0 from campaigns where id = s.campaign_id;
  r := admin_forfeit_submission(s.id, 'views tidak wajar');
  select earned into c1 from campaigns where id = s.campaign_id;
  if r.status <> 'rejected' or r.earned <> 0 or r.qualified_views <> 0 then raise exception 'forfeit state wrong'; end if;
  if c0 - c1 <> s.earned then raise exception 'budget not returned: % -> %', c0, c1; end if;
  -- net of non-reversed earnings for the clip is what was already withdrawn minus what is taken back = 0 owed
  if (select coalesce(sum(amount), 0) from earnings where submission_id = s.id and status <> 'reversed' and payout_request_id is null and amount > 0) <> 0 then
    raise exception 'unpaid earnings left'; end if;
  if (select coalesce(sum(amount), 0) from earnings where submission_id = s.id and status <> 'reversed') <> 0 then
    raise exception 'clip still nets money'; end if;
  if not exists (select 1 from notifications where user_id = s.creator_id and title = 'Klip dihanguskan') then raise exception 'creator not told'; end if;
end $$;
reset role;
select 'view_patterns_forfeit_ok' as result;

-- ── 0075 · report links ──
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select brand_set_report_link('20000000-0000-0000-0000-000000000001', true) as tok \gset
select length(:'tok') = 32 as token_ok, brand_report_link('20000000-0000-0000-0000-000000000001') = :'tok' as same_link;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select brand_set_report_link('20000000-0000-0000-0000-000000000001', true)$$, 'forbidden');
reset role;
set role anon;
select (public_campaign_report(:'tok')) ->> 'title' is not null as public_report_ok,
  jsonb_array_length(public_campaign_report(:'tok') -> 'daily') as days_expect_30,
  public_campaign_report('x') is null as bad_token_null,
  not (public_campaign_report(:'tok') ? 'budget') as no_money;
select pg_temp.expect_error($$select * from campaign_report_links$$, 'permission denied');
reset role;
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select brand_set_report_link('20000000-0000-0000-0000-000000000001', false) is null as off_ok;
select public_campaign_report(:'tok') is null as old_link_dead;
reset role;
select 'report_links_ok' as result;

-- ── 0076 · forecast, weekly report, admin digest ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select brand_campaign_forecast('20000000-0000-0000-0000-000000000001')$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select (brand_campaign_forecast('20000000-0000-0000-0000-000000000001')) ? 'projected_views' as forecast_ok,
  (brand_campaign_forecast('20000000-0000-0000-0000-000000000001') ->> 'projected_views')::bigint
    >= (brand_campaign_forecast('20000000-0000-0000-0000-000000000001') ->> 'qualified_views')::bigint as projection_not_below_now;
select count(*) = 1 and bool_and(weekly_report) as weekly_default_on from my_brands();
select set_brand_weekly_report('10000000-0000-0000-0000-000000000001', false);
select not bool_or(weekly_report) as weekly_off from my_brands();
select set_brand_weekly_report('10000000-0000-0000-0000-000000000001', true);
reset role;
select public.send_brand_weekly_reports() >= 0 as weekly_ok,
  private.admin_daily_digest() >= 0 as digest_ok, private.admin_digest_data() ? 'held_value' as digest_data_ok;
select 'weekly_forecast_digest_ok' as result;

-- ── 0077 · announcements ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error($$select admin_upsert_announcement('{"title":" "}')$$, 'title_required');
select pg_temp.expect_error($$select admin_upsert_announcement('{"title":"x","cta_label":"Buka"}')$$, 'cta_incomplete');
select pg_temp.expect_error($$select admin_upsert_announcement('{"title":"x","cta_label":"Buka","cta_url":"javascript:alert(1)"}')$$, 'cta_url_invalid');
select (admin_upsert_announcement('{"title":"Campaign baru!","body":"Cek TAPP Mega","cta_label":"Lihat","cta_url":"/dashboard/campaigns","audience":"creator"}')).id as ann_id \gset
select admin_upsert_announcement('{"title":"Untuk brand","audience":"brand"}') is not null as brand_ann;
select admin_upsert_announcement('{"title":"Nanti","starts_at":"2099-01-01T00:00:00Z"}') is not null as future_ann;
select count(*) >= 3 as admin_list from admin_announcements();
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select string_agg(title, ',') as creator_sees_expect_campaign from my_announcements();
select pg_temp.expect_error($$select * from admin_announcements()$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000b');
select string_agg(title, ',') as brand_sees_expect_brand from my_announcements();
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select admin_upsert_announcement(jsonb_build_object('id', :'ann_id', 'title', 'Campaign baru!', 'active', false)) is not null as deactivated;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select count(*) as creator_after_off_expect_0 from my_announcements();
select 'announcements_ok' as result;

-- ── 0078 · streak removed ──
select to_regprocedure('public.my_streak()') is null and to_regprocedure('private.creator_streak(uuid)') is null as streak_gone;
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select not (my_monthly_recap() ? 'streak') as recap_without_streak;
select 'streak_removed_ok' as result;

-- ── 0079 · example clips, review presets, finance export ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c2');
select count(*) <= 3 as top_max_3, bool_and(name like '%•••' or name = 'Kamu') as names_masked
from campaign_top_clips('20000000-0000-0000-0000-000000000001');
select pg_temp.expect_error($$select admin_review_presets()$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select jsonb_array_length(admin_review_presets() -> 'rejected') >= 1 as presets_seeded;
select jsonb_array_length((admin_set_review_presets('{"rejected":["A"," A ","B",""],"needs_changes":["C"],"flagged":[]}')) -> 'rejected') as rejected_expect_2;
select pg_temp.expect_error($$select admin_set_review_presets('{"rejected":[]}')$$, 'presets_invalid');
select count(*) >= 0 as export_ok from admin_finance_export(date_trunc('month', now())::date);
select count(*) as export_prev_rows from admin_finance_export((date_trunc('month', now()) - interval '1 month')::date);
reset role;
select 'top_presets_export_ok' as result;

-- ── 0080 · Discord campaign posts ──
select pg_temp.act('00000000-0000-0000-0000-0000000000c1');
select pg_temp.expect_error($$select admin_discord_status()$$, 'forbidden');
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select (admin_discord_status() ->> 'connected')::boolean = false as not_connected;
select pg_temp.expect_error($$select admin_discord_test()$$, 'discord_not_connected');
select pg_temp.expect_error($$select admin_set_discord('https://evil.example.com/api/webhooks/1/x', null, null)$$, 'discord_webhook_invalid');
select (admin_set_discord('https://discord.com/api/webhooks/123456/abcDEF_-xyz', true, false) ->> 'webhook_hint') as hint_expect_tail;
select admin_discord_test() is not null as test_ok;
select (private.discord_campaign_payload(c) -> 'embeds' -> 0 ->> 'title') = c.title as payload_ok,
  jsonb_array_length(private.discord_campaign_payload(c) -> 'embeds' -> 0 -> 'fields') >= 2 as fields_ok
from campaigns c where id = '20000000-0000-0000-0000-000000000001';
select admin_set_discord('', null, null) ->> 'connected' as removed_expect_false;
reset role;
select (private.discord_campaign_payload(c) -> 'components' -> 0 -> 'components' -> 0 ->> 'label') = 'Lihat Campaign' as button_ok,
  (private.discord_campaign_payload(c) -> 'embeds' -> 0 ->> 'description') like '%Detail Campaign%Pembayaran%tersisa%' as format_ok
from campaigns c where id = '20000000-0000-0000-0000-000000000001';
-- 0082: status-aware message for the Edge Function, message id stored back
select (discord_sync_payload('20000000-0000-0000-0000-000000000001') -> 'payload' -> 'embeds' -> 0 ->> 'title') is not null as sync_payload_ok;
do $$ declare j jsonb; begin
  perform discord_set_message('20000000-0000-0000-0000-000000000001', '999');
  update campaigns set status = 'paused' where id = '20000000-0000-0000-0000-000000000001';
  j := discord_sync_payload('20000000-0000-0000-0000-000000000001');
  if j ->> 'message_id' <> '999' or j -> 'payload' ->> 'content' not like '%dijeda%' then raise exception 'sync payload wrong: %', j; end if;
  update campaigns set status = 'completed' where id = '20000000-0000-0000-0000-000000000001';
  if discord_sync_payload('20000000-0000-0000-0000-000000000001') -> 'payload' ? 'components' then raise exception 'finished campaign still has a button'; end if;
end $$;
select 'discord_ok' as result;

-- ── 0083 · delete campaigns with joins/submissions while no money moved ──
select pg_temp.act('00000000-0000-0000-0000-00000000000a');
select pg_temp.expect_error($$select admin_delete_campaign('20000000-0000-0000-0000-000000000001')$$, 'campaign_has_earnings');
do $$ declare c uuid; s uuid; m uuid; k uuid := '00000000-0000-0000-0000-0000000000c1'; begin
  select id into c from upsert_campaign_draft(null, jsonb_build_object('brand_id','10000000-0000-0000-0000-000000000001','title','Delete with clips',
    'cpm',1000,'budget',100000,'platforms',jsonb_build_array('tiktok')));
  update campaigns set status = 'active' where id = c;
  insert into campaign_creators (campaign_id, creator_id, status) values (c, k, 'joined') returning id into m;
  insert into submissions (campaign_id, creator_id, membership_id, platform, post_url, normalized_url, status, published_at)
  values (c, k, m, 'tiktok', 'https://www.tiktok.com/@x/video/777', 'tiktok.com/@x/video/777', 'tracking', now()) returning id into s;
  insert into content_metrics (submission_id, captured_at, views) values (s, now(), 100);
  perform admin_delete_campaign(c, 'salah input');
  if exists (select 1 from campaigns where id = c) or exists (select 1 from submissions where id = s) then raise exception 'not deleted'; end if;
  if not exists (select 1 from notifications where user_id = k and type = 'campaign_removed' and body like '%salah input%') then raise exception 'creator not told'; end if;
end $$;
reset role;
select 'delete_campaign_ok' as result;

-- ── 0085 · finished campaigns (public) ──
set role anon;
select count(*) >= 1 as finished_listed, bool_and(cardinality(platforms) >= 0) as has_platforms from public_finished_campaigns();
reset role;
select 'finished_ok' as result;

-- ─── 0087: reminders + submit-failure log ───
select public.send_first_clip_reminders();
select public.send_verify_reminders();
select public.send_verify_reminders();
do $$ begin
  if exists (select 1 from public.notifications where type = 'verify_reminder' group by user_id having count(*) > 1) then
    raise exception 'verify reminder sent twice within a week';
  end if;
end $$;
select private.admin_digest_data() ? 'submit_failures' as has_failures;
select account_verified from public.admin_creator_funnel;
