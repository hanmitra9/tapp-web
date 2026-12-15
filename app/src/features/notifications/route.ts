import { router } from 'expo-router';
import { supabase } from '@/lib/supabase';
import { track } from '@/lib/analytics';

// Where a notification should take the creator. Data comes from the server-written notification row.
export async function openNotification(data: Record<string, unknown> | undefined) {
  const d = data ?? {};
  track('notification_opened', { type: typeof d.type === 'string' ? d.type : null });
  if (d.type === 'recap' || d.path === '/recap') return router.push('/recap');
  if (d.type === 'earnings_update' || d.type === 'referral') return router.navigate('/dashboard/earnings');
  if (d.type === 'first_clip_reminder' && typeof d.campaign_id === 'string') return router.push({ pathname: '/take/[id]', params: { id: d.campaign_id } });
  if (d.type === 'verify_reminder') return router.push('/profile/socials');
  if (d.type === 'performance_milestone' && typeof d.campaign_id === 'string') return router.push({ pathname: '/workspace/[id]', params: { id: d.campaign_id } });
  // Admin broadcast (0099): optional in-app path, validated server-side as a relative path.
  if (d.type === 'broadcast') return typeof d.link === 'string' && d.link.startsWith('/') ? router.push(d.link as never) : router.push('/notifications');
  if (d.type === 'campaign_deadline' && typeof d.campaign_id === 'string') return router.push({ pathname: '/workspace/[id]', params: { id: d.campaign_id } });
  if (typeof d.ticket_id === 'string' || typeof d.dispute_id === 'string') return router.push('/help');
  if (typeof d.payout_id === 'string') return router.push('/payouts');
  if (typeof d.campaign_id === 'string') return router.push({ pathname: '/campaign/[id]', params: { id: d.campaign_id } });
  if (typeof d.submission_id === 'string') {
    const { data: s } = await supabase.from('my_submissions').select('campaign_id').eq('id', d.submission_id).maybeSingle();
    if (s?.campaign_id) return router.push({ pathname: '/workspace/[id]', params: { id: s.campaign_id as string } });
  }
  if (d.type === 'account_status') return router.navigate('/dashboard');
  router.push('/notifications');
}
