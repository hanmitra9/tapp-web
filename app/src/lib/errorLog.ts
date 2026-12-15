import { Platform } from 'react-native';
import { supabase } from '@/lib/supabase';

// Client error log (0099): crashes and unexpected errors go to `client_errors`, grouped in Admin → Error log.
// Only the message, a short stack, the screen path and app version are sent — no form values, emails or tokens.
const seen = new Map<string, number>();
const scrub = (s: string) => s.replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '<email>').replace(/eyJ[\w-]+\.[\w-]+\.[\w-]+/g, '<jwt>').replace(/\b\d{8,}\b/g, '<num>');

export function logClientError(err: unknown, context?: string) {
  try {
    const e = err as { message?: string; stack?: string; code?: string; name?: string } | null;
    const message = scrub(String(e?.message ?? err ?? 'unknown')).slice(0, 500);
    if (!message || /network request failed|failed to fetch|load failed|AbortError|ResizeObserver loop/i.test(message)) return;
    const key = `${context ?? ''}|${message}`;
    const now = Date.now();
    if ((seen.get(key) ?? 0) > now - 10 * 60_000) return;   // once per 10 min per error per tab
    seen.set(key, now);
    const path = Platform.OS === 'web' && typeof window !== 'undefined' ? window.location.pathname.replace(/[0-9a-f]{8}-[0-9a-f-]{27}/gi, ':id') : null;
    void supabase.rpc('log_client_error', {
      p_source: 'app', p_message: message, p_code: e?.code ? String(e.code).slice(0, 60) : null,
      p_stack: e?.stack ? scrub(String(e.stack)).slice(0, 2000) : null, p_context: context?.slice(0, 120) ?? null, p_path: path,
      p_ua: Platform.OS === 'web' && typeof navigator !== 'undefined' ? navigator.userAgent.slice(0, 200) : Platform.OS,
    }).then(() => {}, () => {});
  } catch { /* never throw from the logger */ }
}

// Uncaught errors and rejected promises on web.
export function installErrorLog() {
  if (Platform.OS !== 'web' || typeof window === 'undefined') return;
  window.addEventListener('error', (ev) => logClientError(ev.error ?? ev.message, 'window.onerror'));
  window.addEventListener('unhandledrejection', (ev) => logClientError(ev.reason, 'unhandledrejection'));
}
