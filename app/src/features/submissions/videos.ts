import { supabase } from '@/lib/supabase';
import type { Platform } from '@/features/creator/options';

// Videos for the "Ambil Campaign" wizard (my-videos Edge Function): read from the public pages of the creator's account.
export type Video = {
  platform: Platform; url: string; thumb: string | null; caption: string | null; author: string | null;
  views: number | null; likes: number | null; comments: number | null; posted_at: string | null;
};
export type VideoList = { supported: boolean; videos: Video[]; unreadable?: boolean };

// Latest posts of one linked account. TikTok can't be listed without a platform login → supported=false (paste a link).
export async function fetchMyVideos(platformId: string): Promise<VideoList> {
  const { data, error } = await supabase.functions.invoke<VideoList>('my-videos', { body: { platform_id: platformId } });
  if (error || !data) return { supported: true, videos: [], unreadable: true };
  return data;
}

// Preview of one pasted link: thumbnail, author, views and posting time when the platform shows them.
// Short TikTok links (vt./vm.tiktok.com) come back expanded in `url`; `url` is null when one couldn't be opened.
export async function previewVideo(url: string): Promise<{ video: Video | null; url: string | null }> {
  const { data, error } = await supabase.functions.invoke<{ video: Video | null; resolved?: string | null }>('my-videos', { body: { url } });
  if (error || !data) return { video: null, url: isShortTikTok(url) ? null : url };
  return { video: data.video ?? null, url: data.resolved === undefined ? url : data.resolved };
}
export const isShortTikTok = (url: string) => /^https?:\/\/(vm|vt)\.tiktok\.com\//i.test(url.trim());

// Records why adding or submitting a clip failed, so admins can see where creators get stuck. Never throws.
export function logSubmitFailure(campaignId: string, stage: 'link' | 'submit', reason: string, url?: string | null) {
  void Promise.resolve(supabase.rpc('log_submit_failure', { p_campaign: campaignId, p_stage: stage, p_reason: reason, p_url: url ?? null })).catch(() => {});
}
