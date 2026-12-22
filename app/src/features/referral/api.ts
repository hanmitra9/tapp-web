import { Platform } from 'react-native';
import { supabase } from '@/lib/supabase';

// Creator referral (0048). Invite link: <site>/register?ref=CODE. The code is kept in this browser until the new
// account exists, then claimed once (claim_referral ignores codes that can't apply).
const KEY = 'tapp:ref';
const store = () => { try { return Platform.OS === 'web' ? globalThis.localStorage ?? null : null; } catch { return null; } };

// Runs at startup: remember ?ref=CODE from the URL.
export function captureReferral() {
  if (Platform.OS !== 'web' || typeof window === 'undefined') return;
  const code = new URLSearchParams(window.location.search).get('ref');
  if (code && /^[A-Za-z0-9]{6,12}$/.test(code)) { try { store()?.setItem(KEY, code.toUpperCase()); } catch { /* storage off */ } }
}

// Code waiting to be claimed (sent along with sign-up, so it survives opening the email link in another browser).
export function pendingReferral(): string | null {
  try { return store()?.getItem(KEY) ?? null; } catch { return null; }
}

// Runs once a creator account is loaded: the code kept in this browser, else the one saved on the account at sign-up.
export async function claimPendingReferral() {
  const local = pendingReferral();
  let code = local;
  let uid: string | null = null;
  if (!code) {
    const { data } = await supabase.auth.getUser();
    uid = data.user?.id ?? null;
    const meta = data.user?.user_metadata?.ref;
    if (typeof meta !== 'string' || !/^[A-Za-z0-9]{6,12}$/.test(meta)) return;
    try { if (uid && store()?.getItem(`${KEY}:done:${uid}`)) return; } catch { /* storage off */ }
    code = meta.toUpperCase();
  }
  const { error } = await supabase.rpc('claim_referral', { p_code: code });
  if (error) return;
  try { if (local) store()?.removeItem(KEY); if (uid) store()?.setItem(`${KEY}:done:${uid}`, '1'); } catch { /* storage off */ }
}

export type Referral = {
  eligible: boolean;             // Founding Clippers only (0112)
  code: string | null; bonus: number; invited: number; rewarded: number; available: number; earned: number;
  friends: { name: string; joined_at: string; rewarded: boolean; clips?: number; paid?: boolean }[];
};
export async function fetchReferral(): Promise<Referral> {
  const { data, error } = await supabase.rpc('my_referral');
  if (error) throw error;
  const d = data as Referral;
  return { ...d, eligible: d.eligible !== false, bonus: Number(d.bonus), invited: Number(d.invited), rewarded: Number(d.rewarded), available: Number(d.available), earned: Number(d.earned), friends: d.friends ?? [] };
}

export const inviteLink = (code: string) => {
  const site = (process.env.EXPO_PUBLIC_SITE_URL ?? 'https://tappcreators.com').replace(/\/$/, '');
  return `${site}/register?ref=${code}`;
};
