import { Linking, Platform as RN } from 'react-native';
import { myId, supabase } from '@/lib/supabase';
import type { Platform } from '@/features/creator/options';

export type Sort = 'recommended' | 'newest' | 'cpm' | 'deadline';
export type Filters = { platforms: Platform[]; categories: string[]; contentTypes: string[]; minCpm: number | null; endingWithinDays: number | null };
export const EMPTY_FILTERS: Filters = { platforms: [], categories: [], contentTypes: [], minCpm: null, endingWithinDays: null };
export const activeFilterCount = (f: Filters) =>
  (f.platforms.length ? 1 : 0) + (f.categories.length ? 1 : 0) + (f.contentTypes.length ? 1 : 0) + (f.minCpm ? 1 : 0) + (f.endingWithinDays ? 1 : 0);

export type FeedItem = {
  id: string; title: string; category: string; content_type: string; brand_name: string; brand_logo: string | null;
  platforms: Platform[]; cpm: number; budget: number; remaining: number; min_views_to_qualify: number;
  submission_deadline: string | null; ends_at: string | null; created_at: string;
  joined: boolean; match_score: number; match_reasons: string[]; banner_url?: string | null;
  creators_joined?: number; joined_initials?: string[];
  prize_pool?: number;   // challenges (0071): total prizes instead of a per-view rate
};

export type UgcBrief = { brand_about?: string; narrative?: string; cta?: string; must_include?: string; caption_rules?: string;
  face?: 'show' | 'hide' | 'either'; duration_min?: number; duration_max?: number };
export type CampaignDetail = {
  id: string; title: string; objective: string | null; description: string | null; category: string; content_type: string;
  status: 'draft' | 'pending_approval' | 'active' | 'paused' | 'ending' | 'completed' | 'archived' | 'cancelled';
  cpm: number; budget: number; remaining: number; min_views_to_qualify: number; max_earning_per_submission: number | null;
  starts_at: string | null; ends_at: string | null; submission_deadline: string | null;
  guidelines_do: string[]; guidelines_dont: string[]; terms: string | null; ugc_brief?: UgcBrief; max_submissions_per_creator?: number | null;
  brand: { name: string; logo_url: string | null; website: string | null };
  platforms: Platform[]; rules: { kind: 'requirement' | 'submission' | 'performance'; body: string }[];
  creators_joined: number; membership: { status: 'joined' | 'left' | 'removed'; joined_at: string } | null;
  join_block: string | null; banner_url?: string | null; joined_initials?: string[];
  challenge?: ChallengeInfo | null;
};
export type Asset = { id: string; kind: 'video' | 'audio' | 'image' | 'document' | 'link'; title: string; url: string | null; storage_path: string | null };

export const PAGE = 20;
const num = (x: unknown) => Number(x ?? 0);

export async function fetchFeed(sort: Sort, f: Filters, offset = 0): Promise<FeedItem[]> {
  const { data, error } = await supabase.rpc('campaign_feed', {
    p_platforms: f.platforms.length ? f.platforms : null, p_categories: f.categories.length ? f.categories : null,
    p_content_types: f.contentTypes.length ? f.contentTypes : null, p_min_cpm: f.minCpm, p_ending_within_days: f.endingWithinDays,
    p_sort: sort, p_limit: PAGE, p_offset: offset,
  });
  if (error) throw error;
  const rows = (data ?? []) as FeedItem[];
  const ids = rows.map((r) => r.id);
  const [banners, joined, prizes] = await Promise.all([fetchBanners(ids), fetchParticipation(ids),
    fetchChallengeInfo(rows.filter((r) => r.content_type === 'challenge').map((r) => r.id))]);
  return rows.map((r) => ({ ...r, cpm: num(r.cpm), budget: num(r.budget), remaining: num(r.remaining), banner_url: banners[r.id] ?? null,
    creators_joined: joined[r.id]?.creators_joined ?? 0, joined_initials: joined[r.id]?.initials ?? [], prize_pool: prizes[r.id]?.prize_pool }));
}

// Challenges (0071): prize list per campaign; the feed/detail RPCs only carry content_type.
export type ChallengeInfo = { prize_pool: number; prizes: number[]; ends_at: string | null; settled_at: string | null };
export async function fetchChallengeInfo(ids: string[]): Promise<Record<string, ChallengeInfo>> {
  if (!ids.length) return {};
  const { data } = await supabase.rpc('challenge_info', { p_ids: ids });
  return Object.fromEntries(((data ?? []) as Record<string, unknown>[]).map((r) => [String(r.id), {
    prize_pool: num(r.prize_pool), prizes: ((r.prizes ?? []) as unknown[]).map(num), ends_at: (r.ends_at as string) ?? null, settled_at: (r.settled_at as string) ?? null,
  }]));
}

// Banner photos (migration 0036) live on campaigns.banner_url; the feed/detail RPCs predate it.
export async function fetchBanners(ids: string[]): Promise<Record<string, string>> {
  if (!ids.length) return {};
  const { data } = await supabase.from('campaigns').select('id, banner_url').in('id', ids).not('banner_url', 'is', null);
  return Object.fromEntries((data ?? []).map((r) => [r.id as string, r.banner_url as string]));
}

// How many creators joined each campaign + initials of the latest ones (migration 0040), for the avatar stack.
export type Participation = { creators_joined: number; initials: string[] };
export async function fetchParticipation(ids: string[]): Promise<Record<string, Participation>> {
  if (!ids.length) return {};
  const { data } = await supabase.rpc('campaign_participation', { p_ids: ids });
  return Object.fromEntries(((data ?? []) as { campaign_id: string; creators_joined: number; initials: string[] | null }[])
    .map((r) => [r.campaign_id, { creators_joined: num(r.creators_joined), initials: r.initials ?? [] }]));
}

export async function fetchCampaign(id: string): Promise<CampaignDetail> {
  const { data, error } = await supabase.rpc('get_campaign', { p_campaign_id: id });
  if (error) throw error;
  const d = data as CampaignDetail;
  const [banners, joined, prizes] = await Promise.all([fetchBanners([d.id]), fetchParticipation([d.id]),
    d.content_type === 'challenge' ? fetchChallengeInfo([d.id]) : Promise.resolve({} as Record<string, ChallengeInfo>)]);
  return { ...d, banner_url: banners[d.id] ?? null, joined_initials: joined[d.id]?.initials ?? [], cpm: num(d.cpm), budget: num(d.budget), remaining: num(d.remaining), creators_joined: num(d.creators_joined),
    challenge: prizes[d.id] ?? null };
}

// RLS only returns assets once the creator has joined.
export async function fetchAssets(campaignId: string): Promise<Asset[]> {
  const { data, error } = await supabase.from('campaign_assets').select('id, kind, title, url, storage_path')
    .eq('campaign_id', campaignId).order('sort');
  if (error) throw error;
  return data as Asset[];
}
export async function assetLink(a: Asset): Promise<string | null> {
  if (a.url) return a.url;
  if (!a.storage_path) return null;
  const { data, error } = await supabase.storage.from('campaign-assets').createSignedUrl(a.storage_path, 60 * 30);
  if (error) throw error;
  return data.signedUrl;
}

// Files are saved straight to the device (Downloads / Files on iPhone) instead of opening in a browser player.
// Only our own files can be saved this way: the site's /assets and the campaign-assets bucket. Links still open.
const fileName = (a: Asset) => {
  const base = (a.storage_path ?? a.url ?? '').split(/[?#]/)[0]!.split('/').pop() ?? '';
  const ext = base.includes('.') ? base.slice(base.lastIndexOf('.')) : '';
  const slug = a.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  return slug ? `${slug}${ext}` : base || 'tapp-file';
};
export const canSave = (a: Asset) => RN.OS === 'web' && a.kind !== 'link' && (!!a.storage_path || sameOrigin(a.url));
function sameOrigin(url: string | null) {
  if (!url || typeof window === 'undefined') return false;
  try { return new URL(url, window.location.href).origin === window.location.origin; } catch { return false; }
}
export async function openAsset(a: Asset): Promise<boolean> {
  if (!canSave(a)) {
    const url = await assetLink(a);
    if (!url) return false;
    await Linking.openURL(url);
    return true;
  }
  const name = fileName(a);
  let href = a.url;
  if (!href) {
    const { data, error } = await supabase.storage.from('campaign-assets').createSignedUrl(a.storage_path!, 60 * 30, { download: name });
    if (error) throw error;
    href = data.signedUrl;
  }
  const el = document.createElement('a');
  el.href = href; el.download = name; el.rel = 'noopener';
  document.body.appendChild(el); el.click(); el.remove();
  return true;
}

export async function joinCampaign(id: string) {
  const { error } = await supabase.rpc('join_campaign', { p_campaign_id: id });
  if (error) throw error;
}
export async function leaveCampaign(id: string) {
  const { error } = await supabase.rpc('leave_campaign', { p_campaign_id: id });
  if (error) throw error;
}

export type Home = { available: number; active: number; qualified_views: number; total_earned: number };

export type MyCampaign = {
  id: string; status: 'joined' | 'left' | 'removed'; joined_at: string;
  campaign: { id: string; title: string; status: CampaignDetail['status']; cpm: number; submission_deadline: string | null; brand: { name: string } | null } | null;
};
export async function fetchMyCampaigns(): Promise<MyCampaign[]> {
  const { data, error } = await supabase.from('campaign_creators')
    .select('id, status, joined_at, campaign:campaigns(id, title, status, cpm, submission_deadline, brand:brands(name))').eq('creator_id', await myId())
    .order('joined_at', { ascending: false });
  if (error) throw error;
  return data as unknown as MyCampaign[];
}

// Challenge standings (0048/0071): ranked on total qualified views; only joined creators (and admins) can read it.
export type Standing = { rank: number; name: string; views: number; is_me: boolean };
export async function fetchStandings(campaignId: string, limit = 10): Promise<Standing[]> {
  const { data, error } = await supabase.rpc('campaign_leaderboard', { p_campaign: campaignId, p_limit: limit });
  if (error) throw error;
  return ((data ?? []) as Record<string, unknown>[]).map((r) => ({ rank: num(r.rank), name: String(r.name), views: num(r.views), is_me: !!r.is_me }));
}
