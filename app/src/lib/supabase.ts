import 'react-native-url-polyfill/auto';
import { createClient } from '@supabase/supabase-js';
import { AppState } from 'react-native';

const url = process.env.EXPO_PUBLIC_SUPABASE_URL;
const anonKey = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY;
if (!url || !anonKey) throw new Error('Missing EXPO_PUBLIC_SUPABASE_URL / EXPO_PUBLIC_SUPABASE_ANON_KEY in .env');

export const supabase = createClient(url, anonKey, {
  auth: {
    // Pass localStorage explicitly. Leaving it undefined lets auth-js pick storage itself, and that probe
    // could fall back to in-memory storage — i.e. a page refresh would log the user out.
    storage: typeof window !== 'undefined' ? window.localStorage : undefined,
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: false,
  },
});

// Refresh tokens only while the tab is visible; recovers expired sessions when it becomes visible again.
AppState.addEventListener('change', (state) => {
  if (state === 'active') supabase.auth.startAutoRefresh();
  else supabase.auth.stopAutoRefresh();
});

// The signed-in user's id. Admin accounts can read every creator's rows under RLS, so creator screens
// must filter on this explicitly instead of trusting RLS to narrow the result to "mine".
export async function myId(): Promise<string> {
  const { data } = await supabase.auth.getSession();
  const id = data.session?.user.id;
  if (!id) throw new Error('not_signed_in');
  return id;
}
