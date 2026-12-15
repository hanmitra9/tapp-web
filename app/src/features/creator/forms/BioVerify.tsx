import Feather from '@expo/vector-icons/Feather';
import FontAwesome6 from '@expo/vector-icons/FontAwesome6';
import { useState, type ReactNode } from 'react';
import { Linking, Pressable, StyleSheet, Text, View } from 'react-native';
import { Button } from '@/components/Button';
import { Notice } from '@/components/Notice';
import { errorMessage } from '@/lib/errors';
import { color, radius, space, type, card } from '@/theme/tokens';
import { checkBio, issueBioCode, requestBioReview, type BioStatus, type LinkedPlatform } from '../api';

const LABEL: Record<string, string> = { tiktok: 'TikTok', instagram: 'Instagram', youtube: 'YouTube' };
const ICON: Record<string, string> = { tiktok: 'tiktok', instagram: 'instagram', youtube: 'youtube' };
const MISSES_BEFORE_MANUAL = 3;   // the bot read the bio but kept missing the code (profile cache can lag)

// "Verifikasi lewat kode bio": put a TAPP code in the TikTok / Instagram bio, then let TAPP read it.
// Manual review is only offered once the bot can't do it (check failed, or the code kept coming back missing).
export function BioVerify({ p, onVerified, onReview }: { p: LinkedPlatform; onVerified: () => void; onReview?: () => void }) {
  const label = LABEL[p.platform] ?? p.platform;
  const where = p.platform === 'youtube' ? 'deskripsi channel' : 'bio';
  const [code, setCode] = useState<string | null>(p.bio_code ?? null);
  const [status, setStatus] = useState<BioStatus | null>(p.bio_status ?? null);
  const [busy, setBusy] = useState<'code' | 'check' | 'review' | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [misses, setMisses] = useState(0);
  const [botFailed, setBotFailed] = useState(false);

  async function getCode() {
    setBusy('code'); setError(null);
    try { const r = await issueBioCode(p.id); setCode(r.code); setStatus(r.status); }
    catch (e) { setError(errorMessage(e)); } finally { setBusy(null); }
  }
  async function check() {
    setBusy('check'); setError(null);
    try {
      const s = await checkBio(p.id); setStatus(s);
      if (s === 'verified') onVerified();
      if (s === 'not_found') setMisses((n) => n + 1);
    } catch (e) {
      const m = errorMessage(e);
      setError(m);
      if (!/Tunggu beberapa detik/.test(m)) setBotFailed(true);
    } finally { setBusy(null); }
  }
  async function review() {
    setBusy('review'); setError(null);
    try { await requestBioReview(p.id); setStatus('review'); onReview?.(); }
    catch (e) { setError(errorMessage(e)); } finally { setBusy(null); }
  }
  async function copy() {
    try { await navigator.clipboard.writeText(code ?? ''); setCopied(true); setTimeout(() => setCopied(false), 1600); } catch { /* clipboard blocked */ }
  }

  const head = (
    <View style={s.head}>
      <View style={s.brand}><FontAwesome6 name={ICON[p.platform] ?? 'link'} brand size={16} color="#FFFFFF" /></View>
      <View style={{ flex: 1 }}>
        <Text style={s.title}>Verifikasi {label}</Text>
        <Text style={s.handle}>@{p.handle}</Text>
      </View>
      {status === 'review' ? <View style={s.pill}><Feather name="clock" size={11} color={color.blueLight} /><Text style={s.pillText}>Dicek tim</Text></View> : null}
    </View>
  );

  if (p.verified_at || status === 'verified') {
    return (
      <View style={s.box}>
        {head}
        <View style={s.ok}>
          <View style={s.okIcon}><Feather name="check" size={14} color="#FFFFFF" /></View>
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={s.waitTitle}>Akun terverifikasi</Text>
            <Text style={s.waitBody}>Cukup sekali. Kode boleh dihapus dari {where}.</Text>
          </View>
        </View>
      </View>
    );
  }

  // Waiting for the team (the bot couldn't read the profile, or the creator asked for it).
  if (status === 'review') {
    return (
      <View style={s.box}>
        {head}
        <View style={s.wait}>
          <Feather name="shield" size={18} color={color.blueLight} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={s.waitTitle}>Sedang dicek tim TAPP</Text>
            <Text style={s.waitBody}>Maks. 1x24 jam. Biarkan kode {code ?? ''} tetap di {where} sampai terverifikasi. Kamu sudah bisa gabung campaign; submit klip terbuka setelah akun terverifikasi.</Text>
          </View>
        </View>
      </View>
    );
  }

  if (!code) {
    return (
      <View style={s.box}>
        {head}
        <Text style={s.body}>Buktikan akun ini milikmu. Dapatkan kode unik, tempel di {where} {label}, lalu bot TAPP mengecek otomatis dalam hitungan detik.</Text>
        <Button label="Dapatkan kode" onPress={getCode} loading={busy === 'code'} />
        <Notice tone="error" message={error} />
      </View>
    );
  }

  const manual = botFailed || misses >= MISSES_BEFORE_MANUAL;
  return (
    <View style={s.box}>
      {head}

      <Step n={1} title="Salin kode">
        <Pressable onPress={copy} style={({ pressed }) => [s.codeBox, pressed && { opacity: 0.85 }]} accessibilityRole="button" accessibilityLabel={`Salin kode ${code}`}>
          <Text style={s.code} selectable>{code}</Text>
          <View style={[s.copyBtn, copied && s.copyOn]}>
            <Feather name={copied ? 'check' : 'copy'} size={13} color={copied ? color.success : color.link} />
            <Text style={[s.copyText, copied && { color: color.success }]}>{copied ? 'Tersalin' : 'Salin'}</Text>
          </View>
        </Pressable>
      </Step>

      <Step n={2} title={`Tempel di ${where} ${label}`}>
        {p.profile_url ? (
          <Pressable onPress={() => Linking.openURL(p.profile_url!)} accessibilityRole="button"
            style={({ pressed }) => [s.open, pressed && { opacity: 0.85 }]}>
            <FontAwesome6 name={ICON[p.platform] ?? 'link'} brand size={15} color="#FFFFFF" />
            <Text style={s.openText}>Buka {label} @{p.handle}</Text>
            <Feather name="arrow-up-right" size={15} color="rgba(255,255,255,0.7)" />
          </Pressable>
        ) : null}
        <Text style={s.hint}>Edit profil → {where} → tempel kode → simpan. Kode boleh dihapus setelah terverifikasi.</Text>
      </Step>

      <Step n={3} title="Cek otomatis" last>
        {status === 'not_found' ? (
          <View style={s.miss}>
            <Feather name="alert-circle" size={15} color={color.warning} />
            <Text style={s.missText}>Kode belum terbaca di {where} @{p.handle}. Pastikan sudah disimpan, tunggu sebentar, lalu cek lagi.</Text>
          </View>
        ) : null}
        {status === 'rejected' ? <Notice tone="error" message={`Tim TAPP belum menemukan kodenya${p.bio_note ? `: ${p.bio_note}` : '.'} Tempel lagi, lalu cek ulang.`} /> : null}
        <Notice tone="error" message={error} />
        <Button label={status === 'not_found' ? 'Cek lagi' : 'Cek sekarang'} onPress={check} loading={busy === 'check'} disabled={busy !== null && busy !== 'check'} />
      </Step>

      {manual ? (
        <View style={s.fallback}>
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={s.fbTitle}>{botFailed ? 'Bot belum bisa membaca profilmu' : 'Kode masih belum terbaca?'}</Text>
            <Text style={s.fbBody}>Minta tim TAPP mengecek manual. Maks. 1x24 jam.</Text>
          </View>
          <Pressable onPress={review} disabled={busy !== null} accessibilityRole="button" style={({ pressed }) => [s.fbBtn, pressed && { opacity: 0.8 }]}>
            <Text style={s.fbBtnText}>{busy === 'review' ? 'Mengirim…' : 'Cek manual'}</Text>
          </Pressable>
        </View>
      ) : null}
    </View>
  );
}

function Step({ n, title, last, children }: { n: number; title: string; last?: boolean; children: ReactNode }) {
  return (
    <View style={s.step}>
      <View style={s.rail}>
        <View style={s.num}><Text style={s.numText}>{n}</Text></View>
        {!last ? <View style={s.railLine} /> : null}
      </View>
      <View style={[s.stepBody, !last && { paddingBottom: space.lg }]}>
        <Text style={s.stepTitle}>{title}</Text>
        {children}
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  box: { gap: space.md, padding: space.lg, marginTop: space.lg, borderRadius: radius.lg, ...card },
  head: { flexDirection: 'row', alignItems: 'center', gap: space.md, marginBottom: space.xs },
  brand: { width: 38, height: 38, borderRadius: 12, alignItems: 'center', justifyContent: 'center', backgroundColor: '#000000',
    borderWidth: 1, borderColor: 'rgba(255,255,255,0.14)' },
  title: { ...type.heading, fontSize: 16, color: color.text },
  handle: { ...type.caption, color: color.textMuted },
  pill: { flexDirection: 'row', alignItems: 'center', gap: 4, paddingHorizontal: 10, height: 26, borderRadius: radius.pill,
    backgroundColor: 'rgba(117,178,244,0.12)', borderWidth: 1, borderColor: 'rgba(117,178,244,0.3)' },
  pillText: { ...type.caption, fontSize: 11.5, color: color.blueLight },
  body: { ...type.caption, color: color.textSecondary, lineHeight: 20 },
  step: { flexDirection: 'row', gap: space.md },
  rail: { alignItems: 'center', width: 24 },
  num: { width: 24, height: 24, borderRadius: 12, alignItems: 'center', justifyContent: 'center', backgroundColor: color.accentSoft,
    borderWidth: 1, borderColor: 'rgba(117,178,244,0.4)' },
  numText: { ...type.caption, fontSize: 12, color: color.link, fontFamily: type.label.fontFamily },
  railLine: { flex: 1, width: 1, backgroundColor: 'rgba(255,255,255,0.1)', marginTop: 4 },
  stepBody: { flex: 1, gap: space.sm },
  stepTitle: { ...type.label, color: color.text, marginTop: 2 },
  codeBox: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingVertical: space.md, paddingLeft: space.lg, paddingRight: space.sm,
    borderRadius: radius.md, borderWidth: 1, borderColor: 'rgba(117,178,244,0.45)', backgroundColor: 'rgba(12,101,196,0.12)' },
  code: { ...type.heading, fontSize: 22, letterSpacing: 2, color: color.text, fontVariant: ['tabular-nums'] },
  copyBtn: { flexDirection: 'row', alignItems: 'center', gap: 5, paddingHorizontal: 12, height: 32, borderRadius: radius.pill,
    backgroundColor: 'rgba(255,255,255,0.06)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.1)' },
  copyOn: { backgroundColor: color.successSoft, borderColor: 'rgba(52,208,122,0.35)' },
  copyText: { ...type.caption, fontSize: 12.5, color: color.link, fontFamily: type.label.fontFamily },
  open: { flexDirection: 'row', alignItems: 'center', gap: space.sm, height: 46, paddingHorizontal: space.lg, borderRadius: radius.md,
    backgroundColor: '#000000', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)' },
  openText: { ...type.label, color: '#FFFFFF', flex: 1 },
  hint: { ...type.caption, fontSize: 12, color: color.textMuted, lineHeight: 17 },
  miss: { flexDirection: 'row', gap: space.sm, padding: space.md, borderRadius: radius.md, backgroundColor: color.warningSoft,
    borderWidth: 1, borderColor: 'rgba(255,176,32,0.25)' },
  missText: { ...type.caption, fontSize: 12.5, color: color.textSecondary, flex: 1, lineHeight: 18 },
  wait: { flexDirection: 'row', gap: space.md, padding: space.md, borderRadius: radius.md, backgroundColor: 'rgba(12,101,196,0.10)',
    borderWidth: 1, borderColor: 'rgba(117,178,244,0.3)' },
  ok: { flexDirection: 'row', alignItems: 'center', gap: space.md, padding: space.md, borderRadius: radius.md, backgroundColor: 'rgba(52,208,122,0.08)',
    borderWidth: 1, borderColor: 'rgba(52,208,122,0.3)' },
  okIcon: { width: 26, height: 26, borderRadius: 13, backgroundColor: color.success, alignItems: 'center', justifyContent: 'center' },
  waitTitle: { ...type.label, color: color.text },
  waitBody: { ...type.caption, fontSize: 12.5, color: color.textSecondary, lineHeight: 18 },
  fallback: { flexDirection: 'row', alignItems: 'center', gap: space.md, padding: space.md, borderRadius: radius.md,
    borderWidth: 1, borderStyle: 'dashed', borderColor: 'rgba(255,255,255,0.16)' },
  fbTitle: { ...type.label, fontSize: 13.5, color: color.text },
  fbBody: { ...type.caption, fontSize: 12, color: color.textMuted },
  fbBtn: { paddingHorizontal: 14, height: 36, borderRadius: radius.pill, alignItems: 'center', justifyContent: 'center',
    backgroundColor: 'rgba(255,255,255,0.06)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.14)' },
  fbBtnText: { ...type.label, fontSize: 13, color: color.text },
});
