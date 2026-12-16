import { supabase } from './supabase';
import type { CheckPoint, Metric } from './engine';

export type SubStatus = 'pending_review' | 'needs_changes' | 'approved' | 'rejected' | 'flagged' | 'tracking' | 'completed';
export type AdminSubmission = { check?: SubmissionCheck | null; req?: CaptionReq | null;
  id: string; campaign_id: string; creator_id: string; platform: string; post_url: string; published_at: string;
  caption: string | null; screenshot_path: string | null; status: SubStatus; review_reason: string | null; reviewed_at: string | null;
  content_state: string; qualified_views: number; earned: number; last_metrics_at: string | null; created_at: string;
  campaign_title: string; campaign_status: string; cpm: number; min_views_to_qualify: number; max_earning_per_submission: number | null;
  budget: number; campaign_earned: number; budget_override: boolean; submission_deadline: string | null; brand_name: string | null;
  creator_name: string | null; creator_username: string | null; creator_status: string; creator_tier: string; creator_founding?: boolean;
  account_handle: string | null; account_followers: number | null; creator_approved: number; creator_rejected: number;
  latest_metric_id: string | null; views: number | null; likes: number | null; comments: number | null; shares: number | null; saves: number | null;
  metrics_captured_at: string | null; metric_count: number; auto_hold_reason: string | null; auto_hold_at: string | null;
  creator_share_pct?: number;   // 0064: creator keeps this %, the rest is the creator platform fee
};
const NUMERIC = ['qualified_views', 'earned', 'cpm', 'min_views_to_qualify', 'max_earning_per_submission', 'budget', 'campaign_earned',
  'account_followers', 'creator_approved', 'creator_rejected', 'views', 'likes', 'comments', 'shares', 'saves', 'metric_count', 'creator_share_pct'] as const;
const norm = (r: Record<string, unknown>) => {
  const o = { ...r };
  for (const k of NUMERIC) if (o[k] != null) o[k] = Number(o[k]);
  return o as unknown as AdminSubmission;
};

export type Queue = 'review' | 'flagged' | 'metrics' | 'tracking' | 'held' | 'closed' | 'payable' | 'paid' | 'topup';
const QUEUE_FILTER: Record<Queue, SubStatus[]> = {
  review: ['pending_review'], flagged: ['flagged'], metrics: ['approved'], tracking: ['tracking'], held: ['tracking'], closed: ['rejected', 'needs_changes'],
  payable: ['approved', 'tracking'], paid: ['completed'], topup: ['completed'],
};

export const heldValue = (s: { views?: number | null; qualified_views: number; cpm: number }) =>
  Math.floor((Math.max(0, Number(s.views ?? 0) - Number(s.qualified_views ?? 0)) * Number(s.cpm ?? 0)) / 1000);
export async function listSubmissions(queue: Queue, search: string): Promise<AdminSubmission[]> {
  let q = supabase.from('admin_submissions').select('*').in('status', QUEUE_FILTER[queue]).limit(200);
  // Review queues: Founding Clippers first, then oldest first (FIFO). Tracking: stalest metrics first.
  q = queue === 'tracking' ? q.order('last_metrics_at', { ascending: true, nullsFirst: true })
    : queue === 'closed' || queue === 'paid' ? q.order('reviewed_at', { ascending: false })
    // Founding Clippers (0096) go first, then oldest first.
    : q.order('creator_founding', { ascending: false }).order('created_at', { ascending: true });
  if (queue === 'held') q = q.not('auto_hold_reason', 'is', null);
  const s = clean(search);
  if (s) q = q.or(`campaign_title.ilike.%${s}%,creator_username.ilike.%${s}%,post_url.ilike.%${s}%`);
  const { data, error } = await q;
  if (error) throw error;
  let rows = (data ?? []).map(norm);
  // Held clips: biggest money at stake first (unqualified views × CPM), then the most views.
  if (queue === 'held') rows = rows.sort((a, b) => heldValue(b) - heldValue(a) || Number(b.views ?? 0) - Number(a.views ?? 0));
  const [checks, reqs] = await Promise.all([fetchChecks(rows.map((r) => r.id)), fetchCaptionReqs([...new Set(rows.map((r) => r.campaign_id))])]);
  return rows.map((r) => ({ ...r, check: checks[r.id] ?? null, req: reqs[r.campaign_id] ?? null }));
}
// Automatic link check made when the creator submitted (migration 0041 / submission-check function).
export type SubmissionCheck = { submission_id: string; status: 'ok' | 'not_owner' | 'not_found' | 'unreadable'; author: string | null;
  views: number | null; likes: number | null; comments: number | null; shares: number | null; note: string | null; checked_at: string;
  posted_at?: string | null; posted_before_join?: boolean;   // 0072: real post time from the platform
  details?: CheckDetails | null };                              // 0100: everything else read from the post page
export type CheckDetails = { caption?: string; hashtags?: string[]; mentions?: string[]; duration_s?: number; saves?: number; music?: string; music_original?: boolean;
  author_name?: string; author_followers?: number; author_videos?: number; author_likes?: number; author_verified?: boolean;
  region?: string; is_ad?: boolean; title?: string; subscribers?: string };
// What the caption must carry: the campaign hashtag plus every #tag / @mention named in the campaign rules.
export type CaptionReq = { tags: string[]; mentions: string[] };
export async function fetchCaptionReqs(ids: string[]): Promise<Record<string, CaptionReq>> {
  if (!ids.length) return {};
  const [{ data: cs }, { data: rs }] = await Promise.all([
    supabase.from('campaigns').select('id, hashtag').in('id', ids),
    supabase.from('campaign_rules').select('campaign_id, body').in('campaign_id', ids)]);
  const out: Record<string, CaptionReq> = {};
  const add = (id: string, list: 'tags' | 'mentions', v: string) => {
    const r = (out[id] ??= { tags: [], mentions: [] }); const k = v.toLowerCase().replace(/^[#@]/, '').replace(/\.$/, '');
    if (k && !r[list].includes(k)) r[list].push(k);
  };
  for (const c of (cs ?? []) as { id: string; hashtag: string | null }[]) if (c.hashtag) add(c.id, 'tags', c.hashtag);
  for (const r of (rs ?? []) as { campaign_id: string; body: string }[])
    for (const m of r.body.matchAll(/(^|[\s(])([#@][A-Za-z0-9_.]{2,30})/g)) add(r.campaign_id, m[2]![0] === '#' ? 'tags' : 'mentions', m[2]!);
  return out;
}
// Each required tag / mention: found in the caption the check read (true), missing (false), or unknown without a caption (null).
export function captionChecks(req: CaptionReq | null | undefined, c: SubmissionCheck | null | undefined, fallback?: string | null, aliases?: (string | null)[]): { label: string; ok: boolean | null }[] {
  if (!req) return [];
  const x = c?.details ?? {};
  const cap = (x.caption ?? x.title ?? fallback ?? '').toLowerCase();
  const tags = new Set((x.hashtags ?? []).map((t) => t.toLowerCase().replace(/^#/, '')));
  for (const m of cap.matchAll(/#([\p{L}0-9_]+)/gu)) tags.add(m[1]!);
  const known = !!cap || tags.size > 0;
  return [
    ...req.tags.map((t) => ({ label: `#${t}`, ok: known ? tags.has(t) : null })),
    // TikTok writes a mention as the account's display name (@TAPP); the real usernames come in details.mentions.
    ...req.mentions.map((m) => ({ label: `@${m}`, ok: (x.mentions ?? []).includes(m) ? true
      : cap ? [m, ...(aliases ?? []).filter((a): a is string => !!a)].some((a) => new RegExp(`@${a.toLowerCase().replace(/[.]/g, '\\.')}(?![\\w.])`, 'i').test(cap)) : null })),
  ];
}
export const likeRate = (c: SubmissionCheck | null | undefined) => (c && c.views && c.likes != null ? c.likes / c.views : null);
export async function fetchCampaignHashtag(id: string): Promise<string | null> {
  const { data } = await supabase.from('campaigns').select('hashtag').eq('id', id).maybeSingle();
  return (data?.hashtag as string | null) ?? null;
}
export async function fetchChecks(ids: string[]): Promise<Record<string, SubmissionCheck>> {
  if (!ids.length) return {};
  const { data } = await supabase.from('submission_checks').select('*').in('submission_id', ids);
  return Object.fromEntries(((data ?? []) as SubmissionCheck[]).map((c) => [c.submission_id, c]));
}
// Views history of one clip, and of the same creator's other clips (for their usual engagement).
export async function fetchCheckLog(id: string): Promise<CheckPoint[]> {
  const { data } = await supabase.from('submission_check_log').select('checked_at, status, views, likes, comments, shares').eq('submission_id', id).order('checked_at');
  return (data ?? []) as CheckPoint[];
}
export async function fetchCreatorLogs(creatorId: string, exceptId: string): Promise<CheckPoint[][]> {
  const { data: subs } = await supabase.from('submissions').select('id').eq('creator_id', creatorId).neq('id', exceptId).order('created_at', { ascending: false }).limit(20);
  const ids = (subs ?? []).map((x) => x.id as string);
  if (!ids.length) return [];
  const { data } = await supabase.from('submission_check_log').select('submission_id, checked_at, status, views, likes, comments, shares').in('submission_id', ids).order('checked_at');
  const by: Record<string, CheckPoint[]> = {};
  for (const r of (data ?? []) as (CheckPoint & { submission_id: string })[]) (by[r.submission_id] ??= []).push(r);
  return Object.values(by);
}
export async function runCheck(id: string): Promise<SubmissionCheck | null> {
  const { data, error } = await supabase.functions.invoke<SubmissionCheck>('submission-check', { body: { submission_id: id } });
  return error || !data?.status ? null : data;
}
export async function getSubmission(id: string) {
  const { data, error } = await supabase.from('admin_submissions').select('*').eq('id', id).single();
  if (error) throw error;
  return norm(data);
}

export type Counts = { pending_review: number; flagged: number; awaiting_first_metrics: number; stale_metrics: number; creators_to_review: number; payouts_open: number; disputes_open: number; tickets_open: number; campaigns_pending: number; auto_held: number };
export async function fetchCounts(): Promise<Counts> {
  const { data, error } = await supabase.from('admin_queue_counts').select('*').single();
  if (error) throw error;
  return Object.fromEntries(Object.entries(data ?? {}).map(([k, v]) => [k, Number(v)])) as Counts;
}

export type Snapshot = { id: string; raw_views: number; qualified_views: number; previous_qualified_views: number; budget_capped: boolean; note: string | null; created_at: string; computed_by: string | null };
export async function fetchHistory(submissionId: string): Promise<{ metrics: Metric[]; snapshots: Snapshot[] }> {
  const [m, s] = await Promise.all([
    supabase.from('content_metrics').select('id, captured_at, views, likes, comments, shares, saves, source')
      .eq('submission_id', submissionId).order('captured_at', { ascending: false }),
    supabase.from('performance_snapshots').select('id, raw_views, qualified_views, previous_qualified_views, budget_capped, note, created_at, computed_by')
      .eq('submission_id', submissionId).order('created_at', { ascending: false }),
  ]);
  if (m.error) throw m.error;
  if (s.error) throw s.error;
  const n = (x: unknown) => Number(x ?? 0);
  return {
    metrics: (m.data ?? []).map((r) => ({ ...r, views: n(r.views), likes: n(r.likes), comments: n(r.comments), shares: n(r.shares), saves: n(r.saves) })),
    snapshots: (s.data ?? []).map((r) => ({ ...r, raw_views: n(r.raw_views), qualified_views: n(r.qualified_views), previous_qualified_views: n(r.previous_qualified_views) })),
  };
}

export async function proofUrl(path: string) {
  const { data, error } = await supabase.storage.from('submission-proofs').createSignedUrl(path, 600);
  if (error) throw error;
  return data.signedUrl;
}

// Strip characters that carry meaning in PostgREST filter syntax.
const clean = (s: string) => s.trim().replace(/[,()%*\\:"']/g, ' ').slice(0, 60).trim();

async function rpc<T>(fn: string, args: Record<string, unknown>): Promise<T> {
  const { data, error } = await supabase.rpc(fn, args);
  if (error) throw error;
  return data as T;
}
// ── Direct payout (0035): accept → pay the clip ──
export type PayTo = { kind: string; provider: string; account_name: string; account_number: string } | null;
export async function fetchPayTo(creatorId: string): Promise<PayTo> {
  const { data, error } = await supabase.from('creator_payout_methods').select('kind, provider, account_name, account_number')
    .eq('creator_id', creatorId).eq('is_default', true).maybeSingle();
  if (error) throw error;
  return data as PayTo;
}
async function tierPct(key: string, tier: string): Promise<number> {
  const { data } = await supabase.from('app_settings').select('value').eq('key', key).maybeSingle();
  return Number((data?.value as Record<string, number> | undefined)?.[tier] ?? 0);
}
export const fetchFeePct = (tier: string) => tierPct('withdrawal_fee_pct', tier);
export const fetchBonusPct = (tier: string) => tierPct('tier_bonus_pct', tier);   // 0037: TAPP-paid bonus by level
export type PaidRow = { id: string; amount: number; fee: number; net_amount: number; processed_reference: string | null; paid_at: string | null };
export async function fetchPaid(submissionId: string): Promise<PaidRow[]> {
  const { data, error } = await supabase.from('payout_requests').select('id, amount, fee, net_amount, processed_reference, paid_at')
    .eq('submission_id', submissionId).eq('status', 'paid').order('paid_at', { ascending: false });
  if (error) throw error;
  return (data ?? []).map((r) => ({ ...r, amount: Number(r.amount), fee: Number(r.fee), net_amount: Number(r.net_amount) })) as PaidRow[];
}
export async function countPayable(): Promise<number> {
  const { count, error } = await supabase.from('submissions').select('id', { count: 'exact', head: true }).in('status', ['approved', 'tracking']);
  if (error) throw error;
  return count ?? 0;
}
// Public counters read from the post page by the public-views Edge Function (no platform login).
export type PublicViews = { views: number; likes: number | null; comments: number | null; shares: number | null; read_at: string } | { error: string };
export async function readPublicViews(submissionId: string): Promise<PublicViews> {
  const { data, error } = await supabase.functions.invoke<PublicViews>('public-views', { body: { submission_id: submissionId } });
  if (error || !data) return { error: 'unreadable' };
  return data;
}
// Accepted views go to the creator's balance (0045); the creator withdraws it from the app.
export const creditSubmission = (id: string, views: number, note: string | null) =>
  rpc('admin_credit_submission', { p_submission_id: id, p_views: views, p_note: note });
export const approveSubmission = (id: string, views: number, note: string | null) =>
  rpc('admin_approve_submission', { p_submission_id: id, p_views: views, p_note: note });
export const reviewSubmission = (id: string, decision: SubStatus, reason: string | null) =>
  rpc('admin_review_submission', { p_submission_id: id, p_decision: decision, p_reason: reason });
export const forfeitSubmission = (id: string, reason: string) =>
  rpc('admin_forfeit_submission', { p_submission_id: id, p_reason: reason });
export const recordMetrics = (id: string, m: { views: number; likes: number; comments: number; shares: number; saves: number; capturedAt: string; state: string }) =>
  rpc<{ id: string }>('admin_record_metrics', {
    p_submission_id: id, p_views: m.views, p_likes: m.likes, p_comments: m.comments, p_shares: m.shares, p_saves: m.saves,
    p_captured_at: m.capturedAt, p_source: 'manual', p_content_state: m.state,
  });
export const qualifyViews = (id: string, metricId: string, qualified: number, note: string | null, allowDecrease: boolean) =>
  rpc('admin_qualify_views', { p_submission_id: id, p_metric_id: metricId, p_qualified_views: qualified, p_note: note, p_allow_decrease: allowDecrease });

// ── Creators ──
export type CreatorStatus = 'pending' | 'verified' | 'active' | 'suspended' | 'banned';
export type AdminCreator = {
  user_id: string; status: CreatorStatus; status_reason: string | null; tier: string; reliability_score: number; main_platform: string | null; niches: string[];
  content_categories: string[]; content_style: string | null; experience_level: string | null; audience: Record<string, string[]>;
  onboarding_completed_at: string | null; created_at: string;
  profile: { full_name: string | null; username: string | null; country: string | null; avatar_url: string | null; founding_clipper_at: string | null } | null;
  platforms: { id: string; platform: string; handle: string; profile_url: string | null; followers: number | null; verified_at: string | null; bio_status: string | null }[];
  payout: { kind: string; provider: string; account_name: string }[];
};
export async function listCreators(status: CreatorStatus, search: string): Promise<AdminCreator[]> {
  let q = supabase.from('creator_profiles')
    .select('user_id, status, status_reason, tier, reliability_score, main_platform, niches, content_categories, content_style, experience_level, audience, onboarding_completed_at, created_at, profile:profiles!inner(full_name, username, country, avatar_url, founding_clipper_at), platforms:creator_platforms(id, platform, handle, profile_url, followers, verified_at, bio_status), payout:creator_payout_methods(kind, provider, account_name)')
    .eq('status', status).order(status === 'verified' ? 'onboarding_completed_at' : 'created_at', { ascending: status === 'verified' }).limit(200);
  const s = clean(search);
  if (s) q = q.or(`username.ilike.%${s}%,full_name.ilike.%${s}%`, { referencedTable: 'profiles' });
  const { data, error } = await q;
  if (error) throw error;
  return data as unknown as AdminCreator[];
}
// Founding Clipper badge (0096).
export async function setFoundingClipper(userId: string, on: boolean) {
  const { error } = await supabase.rpc('admin_set_founding_clipper', { p_user_id: userId, p_on: on });
  if (error) throw error;
}
// ── Blacklist (0066) ──
export type BlockEntry = { id: string; kind: 'email' | 'social' | 'account'; value: string; reason: string | null; creator_id: string | null; created_at: string };
export async function listBlocklist(): Promise<BlockEntry[]> {
  const { data, error } = await supabase.from('blocklist').select('id, kind, value, reason, creator_id, created_at').order('created_at', { ascending: false }).limit(500);
  if (error) throw error;
  return data as BlockEntry[];
}
export const blacklistCreator = (id: string, reason: string) => rpc<number>('admin_blacklist_creator', { p_user_id: id, p_reason: reason });
export const blocklistAdd = (kind: string, value: string, reason: string) => rpc('admin_blocklist_add', { p_kind: kind, p_value: value, p_reason: reason });
export const blocklistRemove = (id: string, note: string) => rpc('admin_blocklist_remove', { p_id: id, p_note: note });

export const setCreatorStatus = (id: string, status: CreatorStatus, reason: string | null) =>
  rpc('admin_set_creator_status', { p_user_id: id, p_status: status, p_reason: reason });
export const verifyPlatform = (id: string, verified: boolean) => rpc('admin_verify_platform', { p_platform_id: id, p_verified: verified });

// ── Payouts ──
export type PayoutStatus = 'requested' | 'reviewing' | 'approved' | 'processing' | 'paid' | 'rejected';
export type AdminPayout = {
  id: string; creator_id: string; amount: number; status: PayoutStatus;
  payout_method: { kind: string; provider: string; account_name: string; account_number: string };
  review_reason: string | null; reviewed_at: string | null; processed_reference: string | null; paid_at: string | null;
  created_at: string; updated_at: string; creator_name: string | null; creator_username: string | null; creator_status: string;
  earning_rows: number; creator_flagged: number; creator_open_disputes: number; creator_paid_total: number; ledger_matches: boolean;
  method_changed_recently: boolean;
  name_mismatch?: boolean;   // 0072: account holder name doesn't match the profile name
  fee: number; fee_pct: number; fee_tier: string | null; net_amount: number;   // migration 034
  bonus: number; bonus_pct: number;   // 0037 level bonus, added at withdrawal since 0045
};
export async function listPayouts(statuses: PayoutStatus[]): Promise<AdminPayout[]> {
  const { data, error } = await supabase.from('admin_payouts').select('*').in('status', statuses)
    .order('created_at', { ascending: !statuses.includes('paid') }).limit(200);
  if (error) throw error;
  return (data ?? []).map((r) => ({ ...r, amount: Number(r.amount), earning_rows: Number(r.earning_rows), creator_flagged: Number(r.creator_flagged),
    creator_open_disputes: Number(r.creator_open_disputes), creator_paid_total: Number(r.creator_paid_total),
    fee: Number(r.fee ?? 0), fee_pct: Number(r.fee_pct ?? 0), net_amount: Number(r.net_amount ?? r.amount) })) as AdminPayout[];
}
export type PayoutEarning = { id: string; amount: number; qualified_views_delta: number; created_at: string; campaign: { title: string } | null; submission_id: string | null; kind?: 'clip' | 'bonus'; note?: string | null };
export async function payoutEarnings(payoutId: string): Promise<PayoutEarning[]> {
  const { data, error } = await supabase.from('earnings').select('id, amount, qualified_views_delta, created_at, submission_id, kind, note, campaign:campaigns(title)')
    .eq('payout_request_id', payoutId).order('created_at');
  if (error) throw error;
  return (data as unknown as PayoutEarning[]).map((e) => ({ ...e, amount: Number(e.amount), qualified_views_delta: Number(e.qualified_views_delta) }));
}
export const updatePayout = (id: string, status: PayoutStatus, reason: string | null, reference: string | null) =>
  rpc('admin_update_payout', { p_payout_id: id, p_status: status, p_reason: reason, p_reference: reference });

// ── Brands ──
export type Brand = { id: string; name: string; slug: string; logo_url: string | null; website: string | null; status: 'pending' | 'active' | 'suspended'; created_at: string };
export async function listBrands(): Promise<Brand[]> {
  const { data, error } = await supabase.from('brands').select('*').order('name');
  if (error) throw error;
  return data as Brand[];
}
// Typed brand name → that brand's id, creating the brand when it doesn't exist yet.
export async function ensureBrand(name: string): Promise<string> {
  const n = name.trim().replace(/\s+/g, ' ');
  if (!n) throw new Error('brand_required');
  const found = await supabase.from('brands').select('id, name').ilike('name', n.replace(/[%_\\]/g, (m) => '\\' + m)).limit(1);
  if (found.error) throw found.error;
  if (found.data?.[0]) return found.data[0].id as string;
  const base = n.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'brand';
  for (const slug of [base, `${base}-${Math.random().toString(36).slice(2, 6)}`]) {
    const { data, error } = await supabase.from('brands').insert({ name: n, slug, status: 'active' }).select('id').single();
    if (!error) return data.id as string;
    if (!/duplicate|unique/i.test(error.message)) throw error;
  }
  throw new Error('brand_slug_taken');
}
export const deleteBrand = (id: string) => rpc('admin_delete_brand', { p_brand_id: id });
export async function saveBrand(b: Partial<Brand> & { name: string; slug: string }) {
  const row = { name: b.name.trim(), slug: b.slug.trim().toLowerCase(), website: b.website?.trim() || null, logo_url: b.logo_url?.trim() || null, status: b.status ?? 'active' };
  const q = b.id ? supabase.from('brands').update(row).eq('id', b.id) : supabase.from('brands').insert(row);
  const { error } = await q;
  if (error) throw error;
}

// ── Campaigns ──
export type CampaignStatus = 'draft' | 'pending_approval' | 'active' | 'paused' | 'ending' | 'completed' | 'archived' | 'cancelled';
export type AdminCampaign = {
  id: string; brand_id: string; brand_name: string | null; title: string; category: string; content_type: string; status: CampaignStatus;
  status_reason: string | null; cpm: number; budget: number; earned: number; paid: number; budget_override: boolean; remaining: number;
  min_views_to_qualify: number; max_earning_per_submission: number | null; starts_at: string | null; ends_at: string | null;
  submission_deadline: string | null; created_at: string; approved_at: string | null; platforms: string[];
  creators_joined: number; submissions: number; approved: number; pending_review: number; qualified_views: number; assets: number;
  // Brand terms (0045): what the brand pays; cpm/budget above are the creator rate and creator-side budget.
  brand_cpm: number; brand_budget: number; creator_share_pct: number; brand_spent: number; budget_fee_pct?: number | null;
};
const CNUM = ['brand_cpm', 'brand_budget', 'creator_share_pct', 'brand_spent', 'cpm', 'budget', 'earned', 'paid', 'remaining', 'min_views_to_qualify', 'max_earning_per_submission', 'creators_joined', 'submissions', 'approved', 'pending_review', 'qualified_views', 'assets'];
export async function listCampaigns(statuses: CampaignStatus[]): Promise<AdminCampaign[]> {
  const { data, error } = await supabase.from('admin_campaigns').select('*').in('status', statuses).order('created_at', { ascending: false }).limit(200);
  if (error) throw error;
  return (data ?? []).map((r) => { const o = { ...r } as Record<string, unknown>; for (const k of CNUM) if (o[k] != null) o[k] = Number(o[k]); return o as AdminCampaign; });
}
export type UgcBrief = { brand_about?: string; narrative?: string; cta?: string; must_include?: string; caption_rules?: string;
  face?: 'show' | 'hide' | 'either'; duration_min?: number; duration_max?: number };
export type CampaignFull = {
  id: string; brand_id: string; title: string; objective: string | null; description: string | null; category: string; content_type: string;
  status: CampaignStatus; cpm: number; budget: number; max_earning_per_submission: number | null; min_views_to_qualify: number;
  starts_at: string | null; ends_at: string | null; submission_deadline: string | null; guidelines_do: string[]; guidelines_dont: string[]; terms: string | null;
  platforms: { platform: string }[]; rules: { kind: string; body: string; sort: number }[]; banner_url: string | null; hashtag: string | null;
  ugc_brief: UgcBrief; max_submissions_per_creator: number | null;
  assets: { id: string; kind: string; title: string; url: string | null; storage_path: string | null; sort: number }[];
  pricing: { brand_cpm: number; brand_budget: number; creator_share_pct: number; budget_fee_pct: number } | null;
};
export async function getCampaignFull(id: string): Promise<CampaignFull> {
  const { data, error } = await supabase.from('campaigns')
    .select('id, brand_id, title, objective, description, category, content_type, status, cpm, max_earning_per_submission, min_views_to_qualify, starts_at, ends_at, submission_deadline, guidelines_do, guidelines_dont, terms, banner_url, hashtag, ugc_brief, max_submissions_per_creator, platforms:campaign_platforms(platform), rules:campaign_rules(kind, body, sort), assets:campaign_assets(id, kind, title, url, storage_path, sort)')
    .eq('id', id).single();
  if (error) throw error;
  const c = data as unknown as CampaignFull;
  // Money columns are only readable through the admin view (0053).
  const { data: money } = await supabase.from('admin_campaigns').select('budget').eq('id', id).maybeSingle();
  c.budget = Number(money?.budget ?? 0);
  const { data: pr } = await supabase.from('campaign_pricing').select('brand_cpm, brand_budget, creator_share_pct, budget_fee_pct').eq('campaign_id', id).maybeSingle();
  const pricing = pr ? { brand_cpm: Number(pr.brand_cpm), brand_budget: Number(pr.brand_budget), creator_share_pct: Number(pr.creator_share_pct), budget_fee_pct: Number(pr.budget_fee_pct ?? 0) } : null;
  return { ...c, pricing, cpm: Number(c.cpm), budget: Number(c.budget), rules: [...c.rules].sort((a, b) => a.sort - b.sort), assets: [...c.assets].sort((a, b) => a.sort - b.sort) };
}
// ── Campaign hashtag reach (0043) ──
export type HashtagStat = { hashtag: string; platform: string; video_count: number; view_count: number; captured_at: string };
export const setCampaignHashtag = (campaignId: string, tag: string | null) => rpc('admin_set_campaign_hashtag', { p_campaign_id: campaignId, p_hashtag: tag });
export async function fetchHashtagStats(campaignId: string): Promise<HashtagStat[]> {
  const { data } = await supabase.from('campaign_hashtag_stats').select('hashtag, platform, video_count, view_count, captured_at').eq('campaign_id', campaignId).order('captured_at');
  return ((data ?? []) as HashtagStat[]).map((r) => ({ ...r, video_count: Number(r.video_count), view_count: Number(r.view_count) }));
}
export async function refreshHashtag(campaignId: string) {
  const { error } = await supabase.functions.invoke('hashtag-stats', { body: { campaign_id: campaignId } });
  if (error) throw error;
}
// ── Campaign banner (0036): same shape as the TAPP Campaign card header ──
export const BANNER_RULES = 'Rasio 2:1 (mis. 1200 × 600 px), minimal 1200 × 600 px, JPG / PNG / WebP, maks 2 MB.';
export async function checkBanner(file: File): Promise<string | null> {
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) return 'Format harus JPG, PNG, atau WebP.';
  if (file.size > 2 * 1024 * 1024) return 'Ukuran file maksimal 2 MB.';
  const url = URL.createObjectURL(file);
  try {
    const img = await new Promise<HTMLImageElement>((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = bad; i.src = url; });
    if (img.naturalWidth < 1200 || img.naturalHeight < 600) return `Gambar terlalu kecil (${img.naturalWidth} × ${img.naturalHeight}). Minimal 1200 × 600 px.`;
    const r = img.naturalWidth / img.naturalHeight;
    if (r < 1.9 || r > 2.1) return `Rasio harus 2:1 (lebar 2× tinggi). Gambar ini ${img.naturalWidth} × ${img.naturalHeight}.`;
    return null;
  } catch { return 'Gambar tidak bisa dibaca.'; } finally { URL.revokeObjectURL(url); }
}
export async function uploadBanner(campaignId: string, file: File): Promise<string> {
  const ext = file.type === 'image/png' ? 'png' : file.type === 'image/webp' ? 'webp' : 'jpg';
  const path = `${campaignId}/${Date.now()}.${ext}`;
  const up = await supabase.storage.from('campaign-banners').upload(path, file, { contentType: file.type, upsert: false });
  if (up.error) throw up.error;
  const url = supabase.storage.from('campaign-banners').getPublicUrl(path).data.publicUrl;
  await rpc('admin_set_campaign_banner', { p_campaign_id: campaignId, p_url: url });
  return url;
}
export const removeBanner = (campaignId: string) => rpc('admin_set_campaign_banner', { p_campaign_id: campaignId, p_url: null });
export const upsertCampaignDraft = (id: string | null, p: Record<string, unknown>) => rpc<{ id: string }>('upsert_campaign_draft', { p_id: id, p });
export const setUgcBrief = (id: string, brief: Record<string, unknown>) => rpc('set_campaign_ugc_brief', { p_id: id, p: brief });
export const setSubmissionCap = (id: string, max: number) => rpc('admin_set_submission_cap', { p_campaign_id: id, p_max: max });
export const deleteCampaign = (id: string, reason: string | null) => rpc('admin_delete_campaign', { p_campaign_id: id, p_reason: reason });
export type DeletePreview = { submissions: number; creators: number; has_earnings: boolean; has_subscription: boolean };
export const deleteCampaignPreview = (id: string) => rpc<DeletePreview>('admin_delete_campaign_preview', { p_campaign_id: id });
export const updateCampaignCopy = (id: string, p: Record<string, unknown>) => rpc('admin_update_campaign_copy', { p_id: id, p });
export const submitForApproval = (id: string) => rpc('submit_campaign_for_approval', { p_campaign_id: id });
export const setCampaignStatus = (id: string, status: CampaignStatus, reason: string | null) => rpc('admin_set_campaign_status', { p_campaign_id: id, p_status: status, p_reason: reason });
export const adjustBudget = (id: string, budget: number, override: boolean, reason: string) =>
  rpc('admin_adjust_campaign_budget', { p_campaign_id: id, p_budget: budget, p_override: override, p_reason: reason });
export async function platformBreakdown(id: string) {
  const { data, error } = await supabase.rpc('campaign_platform_breakdown', { p_campaign_id: id });
  if (error) throw error;
  return (data as { platform: string; submissions: number; approved: number; qualified_views: number; earned: number }[])
    .map((r) => ({ ...r, submissions: Number(r.submissions), approved: Number(r.approved), qualified_views: Number(r.qualified_views), earned: Number(r.earned) }));
}
export async function addAssetLink(campaignId: string, kind: string, title: string, url: string, sort: number) {
  const { error } = await supabase.from('campaign_assets').insert({ campaign_id: campaignId, kind, title: title.trim(), url: url.trim(), sort });
  if (error) throw error;
}
export async function uploadAsset(campaignId: string, file: File, title: string, sort: number) {
  const kind = file.type.startsWith('video') ? 'video' : file.type.startsWith('audio') ? 'audio' : file.type.startsWith('image') ? 'image' : 'document';
  const path = `${campaignId}/${Date.now()}-${file.name.replace(/[^\w.-]+/g, '_')}`;
  const up = await supabase.storage.from('campaign-assets').upload(path, file, { contentType: file.type || undefined });
  if (up.error) throw up.error;
  const { error } = await supabase.from('campaign_assets').insert({ campaign_id: campaignId, kind, title: title.trim() || file.name, storage_path: path, sort });
  if (error) throw error;
}
export async function deleteAsset(id: string) {
  const { error } = await supabase.from('campaign_assets').delete().eq('id', id);
  if (error) throw error;
}

// ── Disputes ──
export type DisputeStatus = 'open' | 'under_review' | 'resolved' | 'rejected';
export type AdminDispute = {
  id: string; raised_by: string; submission_id: string | null; payout_request_id: string | null; reason: string; status: DisputeStatus;
  resolution: string | null; resolved_at: string | null; created_at: string; raiser_name: string | null; raiser_username: string | null;
  post_url: string | null; submission_status: string | null; submission_reason: string | null; submission_campaign: string | null;
  payout_amount: number | null; payout_status: string | null; payout_reason: string | null;
};
export async function listDisputes(statuses: DisputeStatus[]): Promise<AdminDispute[]> {
  const { data, error } = await supabase.from('admin_disputes').select('*').in('status', statuses).order('created_at', { ascending: true }).limit(200);
  if (error) throw error;
  return (data ?? []).map((d) => ({ ...d, payout_amount: d.payout_amount == null ? null : Number(d.payout_amount) })) as AdminDispute[];
}
export const resolveDispute = (id: string, status: DisputeStatus, resolution: string | null) =>
  rpc('admin_resolve_dispute', { p_id: id, p_status: status, p_resolution: resolution });

// ── Support ──
export type TicketStatus = 'open' | 'pending' | 'resolved' | 'closed';
export type AdminTicket = {
  id: string; user_id: string; category: string; subject: string; body: string; related_id: string | null; status: TicketStatus;
  admin_reply: string | null; replied_at: string | null; created_at: string; user_name: string | null; user_username: string | null;
};
export async function listTickets(statuses: TicketStatus[]): Promise<AdminTicket[]> {
  const { data, error } = await supabase.from('admin_tickets').select('*').in('status', statuses).order('created_at', { ascending: true }).limit(200);
  if (error) throw error;
  return data as AdminTicket[];
}
export const replyTicket = (id: string, reply: string, status: TicketStatus) => rpc('admin_reply_ticket', { p_id: id, p_reply: reply, p_status: status });

// ── Audit ──
export type AuditRow = { id: number; actor_id: string | null; actor_username: string | null; actor_name: string | null; actor_role: string | null;
  action: string; entity_type: string; entity_id: string | null; before: unknown; after: unknown; metadata: unknown; created_at: string };
export async function listAudit(f: { entity: string; action: string; before?: number }): Promise<AuditRow[]> {
  let q = supabase.from('admin_audit_logs').select('*').order('id', { ascending: false }).limit(50);
  if (f.entity) q = q.eq('entity_type', f.entity);
  const a = clean(f.action);
  if (a) q = q.ilike('action', `${a}%`);
  if (f.before) q = q.lt('id', f.before);
  const { data, error } = await q;
  if (error) throw error;
  return data as AuditRow[];
}

// ── Growth ──
export type Funnel = { signed_up: number; onboarded: number; approved: number; joined_campaign: number; submitted: number;
  approved_submission: number; earned: number; paid_out: number; account_verified: number };
export async function fetchFunnel(): Promise<Funnel> {
  const { data, error } = await supabase.from('admin_creator_funnel').select('*').single();
  if (error) throw error;
  return Object.fromEntries(Object.entries(data ?? {}).map(([k, v]) => [k, Number(v)])) as Funnel;
}
export type SubmitFailure = { id: number; created_at: string; stage: 'link' | 'submit'; reason: string; url: string | null;
  user_id: string | null; username: string | null; full_name: string | null; campaign_id: string | null; campaign: string | null };
export async function fetchSubmitFailures(): Promise<SubmitFailure[]> {
  const { data, error } = await supabase.from('admin_submit_failures').select('*').order('created_at', { ascending: false }).limit(50);
  if (error) throw error;
  return (data ?? []) as SubmitFailure[];
}
export type WeeklyRow = { week: string; event: string; events: number; users: number };
export async function fetchWeekly(): Promise<WeeklyRow[]> {
  const { data, error } = await supabase.from('admin_weekly_activity').select('*').order('week', { ascending: false });
  if (error) throw error;
  return (data ?? []).map((r) => ({ ...r, events: Number(r.events), users: Number(r.users) })) as WeeklyRow[];
}

// ── Brand people (invites) ──
export type BrandPerson = { kind: 'member' | 'invite'; user_id: string | null; email: string; role: string; created_at: string; invite_id: string | null; expires_at: string | null };
export async function listBrandPeople(brandId: string): Promise<BrandPerson[]> {
  const { data, error } = await supabase.rpc('admin_brand_people', { p_brand_id: brandId });
  if (error) throw error;
  return data as BrandPerson[];
}
export const inviteBrandMember = (brandId: string, email: string, role: string) =>
  rpc('admin_invite_brand_member', { p_brand_id: brandId, p_email: email, p_role: role });
export const revokeBrandInvite = (id: string) => rpc('admin_revoke_brand_invite', { p_invite_id: id });
export const removeBrandMember = (brandId: string, userId: string) => rpc('admin_remove_brand_member', { p_brand_id: brandId, p_user_id: userId });

// ── Meetings (brand booking from the website /meeting) ──
export type MeetingStatus = 'new' | 'scheduled' | 'done' | 'cancelled';
export type Meeting = { id: string; name: string; company: string; email: string; whatsapp: string | null; goal: string | null;
  budget_range: string | null; slot: string; status: MeetingStatus; meet_link: string | null; admin_note: string | null; handled_at: string | null; created_at: string };
export async function listMeetings(statuses: MeetingStatus[]): Promise<Meeting[]> {
  const { data, error } = await supabase.from('meeting_requests').select('*').in('status', statuses).order('slot', { ascending: true }).limit(200);
  if (error) throw error;
  return data as Meeting[];
}
export async function countNewMeetings(): Promise<number> {
  const { count, error } = await supabase.from('meeting_requests').select('id', { count: 'exact', head: true }).eq('status', 'new');
  if (error) return 0;   // table not migrated yet: keep the nav quiet
  return count ?? 0;
}
export const updateMeeting = (id: string, status: MeetingStatus, meetLink: string | null, note: string | null) =>
  rpc('admin_update_meeting', { p_id: id, p_status: status, p_meet_link: meetLink, p_note: note });

// ── Webinar registrations (website /webinar, migration 088) ──
export type WebinarReg = { id: string; event: string; name: string; whatsapp: string; email: string | null; city: string; age_range: string;
  occupation: string; platforms: string[]; handle: string | null; experience: string; source: string; question: string | null; created_at: string };
export async function listWebinarRegs(): Promise<WebinarReg[]> {
  const { data, error } = await supabase.from('webinar_registrations').select('*').order('created_at', { ascending: false }).limit(5000);
  if (error) throw error;
  return data as WebinarReg[];
}

// ── Automatic view filtering (migration 030) ──
export type AutoQualify = { enabled: boolean; held: number; auto_24h: number; manual_24h: number };
export async function fetchAutoQualify(): Promise<AutoQualify> {
  const d = await rpc<Record<string, unknown>>('admin_auto_qualify_status', {});
  return { enabled: !!d.enabled, held: Number(d.held ?? 0), auto_24h: Number(d.auto_24h ?? 0), manual_24h: Number(d.manual_24h ?? 0) };
}
export const setAutoQualify = (enabled: boolean) => rpc('admin_set_auto_qualify', { p_enabled: enabled });

// ── Platform connections (migration 032) ──
export type ConnStatus = 'connected' | 'expired' | 'revoked' | 'error';
export type Connection = {
  id: string; creator_id: string; full_name: string | null; username: string | null; platform: string; handle: string | null;
  status: ConnStatus; scopes: string[]; token_expires_at: string | null; last_synced_at: string | null; last_error: string | null;
  connected_at: string; revoked_at: string | null; verified: boolean; tracked: number; last_api_metric_at: string | null;
};
// ── Bio code reviews (0039) ──
export type BioReview = { id: string; platform: string; handle: string; profile_url: string | null; followers: number | null; bio_code: string;
  bio_note: string | null; bio_checked_at: string | null; full_name: string | null; username: string | null };
export async function listBioReviews(): Promise<BioReview[]> {
  const { data, error } = await supabase.from('admin_bio_reviews').select('*').order('bio_checked_at', { ascending: true, nullsFirst: true });
  if (error) throw error;
  return (data ?? []) as BioReview[];
}
export const reviewBio = (id: string, ok: boolean, note: string | null) => rpc('admin_review_bio', { p_platform_id: id, p_ok: ok, p_note: note });

export async function listConnections(status: ConnStatus | null, search: string): Promise<Connection[]> {
  const rows = await rpc<Record<string, unknown>[]>('admin_platform_connections', { p_status: status, p_search: search.trim() || null });
  return (rows ?? []).map((r) => ({ ...r, tracked: Number(r.tracked ?? 0) }) as unknown as Connection);
}
// Linked accounts (0103): what creators connected with the bio code.
export type AccountFilter = 'verified' | 'pending' | 'all';
export type LinkedAccount = { id: string; creator_id: string; full_name: string | null; username: string | null; founding: boolean; platform: string;
  handle: string; profile_url: string | null; followers: number | null; verified_at: string | null; bio_status: string | null; bio_note: string | null;
  linked_at: string; clips: number; clips_paid: number; last_check_at: string | null; other_creators: number };
export async function listLinkedAccounts(filter: AccountFilter, search: string): Promise<LinkedAccount[]> {
  const rows = await rpc<Record<string, unknown>[]>('admin_linked_accounts', { p_filter: filter, p_search: search.trim() || null });
  return (rows ?? []).map((r) => ({ ...r, followers: r.followers == null ? null : Number(r.followers), clips: Number(r.clips ?? 0),
    clips_paid: Number(r.clips_paid ?? 0), other_creators: Number(r.other_creators ?? 0) }) as LinkedAccount);
}
export const unverifyPlatform = (id: string, reason: string) => rpc('admin_unverify_platform', { p_platform_id: id, p_reason: reason });
export const disconnectPlatform = (id: string, reason: string, unverify: boolean) =>
  rpc('admin_disconnect_platform', { p_connection_id: id, p_reason: reason, p_unverify: unverify });

// ── Finance (0068): brand deposits/refunds, monthly recap, uptime ──
export type LedgerEntry = { id: string; brand_id: string; brand_name: string; campaign_id: string | null; campaign_title: string | null;
  kind: 'deposit' | 'refund'; amount: number; fee_pct: number; fee: number; net: number; invoice_no: string; reference: string | null; note: string | null; created_at: string };
const LNUM = ['amount', 'fee_pct', 'fee', 'net'] as const;
export async function listLedger(): Promise<LedgerEntry[]> {
  const { data, error } = await supabase.from('admin_brand_ledger').select('*').order('created_at', { ascending: false }).limit(300);
  if (error) throw error;
  return (data ?? []).map((r) => { const o = { ...r } as Record<string, unknown>; for (const k of LNUM) o[k] = Number(o[k]); return o as LedgerEntry; });
}
export const recordDeposit = (brandId: string, campaignId: string | null, amount: number, reference: string, note: string) =>
  rpc<LedgerEntry>('admin_record_deposit', { p_brand_id: brandId, p_campaign_id: campaignId, p_amount: amount, p_reference: reference, p_note: note });
export type RefundPreview = { deposit: number; spent: number; unspent_deposit: number; base: number; fee_pct: number; fee: number; net: number;
  pending_reviews: number; status: CampaignStatus; already_refunded: boolean };
export const refundPreview = (id: string, tappFault: boolean) => rpc<RefundPreview>('admin_refund_preview', { p_campaign_id: id, p_tapp_fault: tappFault });
export const refundCampaign = (id: string, tappFault: boolean, reference: string, note: string) =>
  rpc<LedgerEntry>('admin_refund_campaign', { p_campaign_id: id, p_tapp_fault: tappFault, p_reference: reference, p_note: note });
export type FinanceMonth = { month: string; deposits: number; service_fees: number; creator_gross: number; creator_fees: number; creator_net: number;
  withdrawals_paid: number; withdrawal_fees: number; bonuses: number; refunds: number; refund_fees: number; refunds_paid: number };
export async function financeMonthly(months = 12): Promise<FinanceMonth[]> {
  const rows = await rpc<Record<string, unknown>[]>('admin_finance_monthly', { p_months: months });
  return (rows ?? []).map((r) => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, k === 'month' ? v : Number(v)])) as FinanceMonth);
}
export type UptimeCheck = { target: 'site' | 'mailer'; status_code: number | null; ok: boolean | null; created_at: string };
export async function latestUptime(): Promise<UptimeCheck[]> {
  const { data, error } = await supabase.from('uptime_checks').select('target, status_code, ok, created_at').not('ok', 'is', null)
    .order('created_at', { ascending: false }).limit(40);
  if (error) throw error;
  return data as UptimeCheck[];
}

// ── Payment account (0071): where brands transfer; printed on invoices and bill emails ──
export type PaymentAccount = { bank: string; number: string; name: string };
let accountCache: Promise<PaymentAccount | null> | null = null;
export function getPaymentAccount(fresh = false): Promise<PaymentAccount | null> {
  if (fresh || !accountCache) accountCache = rpc<PaymentAccount | null>('admin_payment_account', {}).catch(() => null);
  return accountCache;
}
export async function setPaymentAccount(bank: string, number: string, name: string) {
  const v = await rpc<PaymentAccount>('admin_set_payment_account', { p_bank: bank, p_number: number, p_name: name });
  accountCache = Promise.resolve(v);
  return v;
}

// ── Challenges (0071): TAPP-run weekly prize campaigns ──
export const setChallenge = (id: string, pool: number, prizes: number[] | null) =>
  rpc('admin_set_challenge', { p_campaign_id: id, p_pool: pool, p_prizes: prizes });
export const settleChallenge = (id: string, force: boolean) => rpc<number>('admin_settle_challenge', { p_campaign_id: id, p_force: force });
export type ChallengeRow = { rank: number; creator_id: string; creator_name: string | null; username: string | null; views: number; prize: number | null };
export async function challengeRanking(id: string): Promise<ChallengeRow[]> {
  const rows = await rpc<Record<string, unknown>[]>('admin_challenge_ranking', { p_campaign_id: id });
  return (rows ?? []).map((r) => ({ ...r, rank: Number(r.rank), views: Number(r.views), prize: r.prize == null ? null : Number(r.prize) }) as ChallengeRow);
}
export type ChallengeInfo = { prize_pool: number; prizes: number[]; ends_at: string | null; settled_at: string | null };
export async function challengeInfo(id: string): Promise<ChallengeInfo | null> {
  const rows = await rpc<Record<string, unknown>[]>('challenge_info', { p_ids: [id] });
  const r = rows?.[0];
  return r ? { prize_pool: Number(r.prize_pool), prizes: ((r.prizes ?? []) as unknown[]).map(Number), ends_at: (r.ends_at as string) ?? null, settled_at: (r.settled_at as string) ?? null } : null;
}

// In-app announcements (0077): banners at the top of the creator / brand home screen.
export type Announcement = { id: string; title: string; body: string; cta_label: string | null; cta_url: string | null; tone: 'info' | 'success' | 'warning';
  audience: 'creator' | 'brand' | 'all'; starts_at: string; ends_at: string | null; active: boolean; created_at: string };
export const listAnnouncements = () => rpc<Announcement[]>('admin_announcements', {});
export const saveAnnouncement = (a: Partial<Announcement>) => rpc<Announcement>('admin_upsert_announcement', { p: a });
export const deleteAnnouncement = (id: string) => rpc<void>('admin_delete_announcement', { p_id: id });

// Review reason templates (0079), kept in app_settings.review_presets.
export type ReviewPresets = { rejected: string[]; needs_changes: string[]; flagged: string[] };
export const getReviewPresets = () => rpc<ReviewPresets>('admin_review_presets', {});
export const setReviewPresets = (p: ReviewPresets) => rpc<ReviewPresets>('admin_set_review_presets', { p });
// Every money movement in one month (0079) for the bookkeeping CSV.
export type FinanceRow = { at: string; kind: string; party: string; campaign: string | null; invoice: string | null; amount: number; fee: number; net: number;
  reference: string | null; note: string | null };
export const financeExport = (month: string) => rpc<FinanceRow[]>('admin_finance_export', { p_month: month });

// Discord (0080): new active campaigns are posted to a channel webhook.
export type DiscordStatus = { connected: boolean; enabled: boolean; mention_all: boolean; webhook_hint: string | null; last_sent_at: string | null;
  last_status: number | null; last_error: string | null; campaigns: { id: string; title: string; posted_at: string | null }[] };
export const discordStatus = () => rpc<DiscordStatus>('admin_discord_status', {});
export const setDiscord = (url: string | null, enabled: boolean | null, mentionAll: boolean | null) =>
  rpc<DiscordStatus>('admin_set_discord', { p_url: url, p_enabled: enabled, p_mention_all: mentionAll });
export const discordTest = () => rpc<number>('admin_discord_test', {});
export const discordPostCampaign = (id: string) => rpc<number>('admin_discord_post_campaign', { p_campaign_id: id });
// Daily payout recap to the #payout channel (0089), posted at 19.00 WIB.
export type PayoutDiscordStatus = { connected: boolean; enabled: boolean; webhook_hint: string | null; last_sent_at: string | null;
  last_status: number | null; last_error: string | null; today: { views: number; clips: number; creators: number; earned: number } };
export const payoutDiscordStatus = () => rpc<PayoutDiscordStatus>('admin_discord_payout_status', {});
export const setPayoutDiscord = (url: string | null, enabled: boolean | null) =>
  rpc<PayoutDiscordStatus>('admin_set_discord_payout', { p_url: url, p_enabled: enabled });
export const payoutDiscordTest = () => rpc<number>('admin_discord_payout_test', {});

// Website traffic (0099): first-party page views from tappcreators.com.
export type SiteStats = { days: number; views: number; visitors: number; mobile_pct: number; signups: number;
  daily: { day: string; views: number; visitors: number; signups: number }[];
  pages: { path: string; views: number; visitors: number }[]; sources: { source: string; visitors: number }[] };
export const fetchSiteStats = (days: number) => rpc<SiteStats>('admin_site_stats', { p_days: days });

// Client error log (0099): crashes and unexpected errors from the app, grouped by message.
export type ClientError = { message: string; code: string | null; context: string | null; hits: number; users: number; first_at: string; last_at: string;
  resolved: boolean; path: string | null; stack: string | null; ua: string | null };
export const fetchClientErrors = (days: number) => rpc<ClientError[]>('admin_client_errors', { p_days: days });
export const resolveClientError = (message: string) => rpc<number>('admin_resolve_client_error', { p_message: message });

// Broadcast (0099): in-app notification + push (+ optional email) to a creator segment.
export type Segment = 'all' | 'unverified' | 'no_payout' | 'no_clip' | 'founding';
export const broadcastPreview = (segment: Segment) => rpc<{ recipients: number; emailable: number }>('admin_broadcast_preview', { p_segment: segment });
export const sendBroadcast = (b: { segment: Segment; title: string; body: string; link: string | null; email: boolean }) =>
  rpc<{ id: string; notified: number; emailed: number }>('admin_broadcast', { p_segment: b.segment, p_title: b.title, p_body: b.body, p_link: b.link, p_email: b.email });
export type BroadcastLog = { at: string; segment: Segment; title: string; notified: number; emailed: number };
export const listBroadcasts = () => rpc<BroadcastLog[]>('admin_broadcasts', {});

// ── Views naik (0102): growth on paid clips, auto top-ups waiting for an admin, or held by the fraud filters ──
export type Topup = { submission_id: string; creator_id: string; creator_username: string | null; creator_founding: boolean; campaign_id: string;
  campaign_title: string; platform: string; post_url: string; cpm: number; paid_views: number; paid_amount: number; latest_views: number | null;
  last_metrics_at: string | null; pending_views: number; pending_amount: number; pending_since: string | null; hold_reason: string | null; held_amount: number };
export async function fetchTopups(): Promise<Topup[]> {
  const rows = await rpc<Record<string, unknown>[]>('admin_topups', {});
  return (rows ?? []).map((r) => ({ ...r, cpm: Number(r.cpm), paid_views: Number(r.paid_views), paid_amount: Number(r.paid_amount),
    latest_views: r.latest_views == null ? null : Number(r.latest_views), pending_views: Number(r.pending_views), pending_amount: Number(r.pending_amount),
    held_amount: Number(r.held_amount) })) as Topup[];
}
export const decideTopups = (ids: string[], approve: boolean, reason: string | null) =>
  rpc<number>('admin_topup_decide', { p_submission_ids: ids, p_approve: approve, p_reason: reason });
