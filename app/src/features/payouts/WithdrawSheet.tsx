import Feather from '@expo/vector-icons/Feather';
import { LinearGradient } from 'expo-linear-gradient';
import { Image, Modal, Pressable, StyleSheet, Text, View } from 'react-native';
import { Button } from '@/components/Button';
import { Notice } from '@/components/Notice';
import { ProviderTile } from '@/features/creator/PaymentMethodSheet';
import { maskAccount } from '@/features/creator/handles';
import { dateLabel, idr } from '@/lib/format';
import { color, gradient, radius, space, type } from '@/theme/tokens';
import { PAYOUT_STATUS, type Payout, type PayoutStatus } from './api';

type Method = { provider: string; account_name: string; account_number: string };
export type Breakdown = { balance: number; levelBonus: number; levelPct: number; refBonus: number; feePct: number; platformFee: number; transferFee: number; net: number };

// "Tarik saldo" confirmation in TAPP style (replaces the browser confirm box): what you get, where it goes, how long it takes.
export function WithdrawSheet({ visible, b, method, busy, error, onConfirm, onClose }: {
  visible: boolean; b: Breakdown | null; method: Method | null; busy: boolean; error: string | null;
  onConfirm: () => void; onClose: () => void;
}) {
  if (!b || !method) return null;
  const rows: [string, number, 'plus' | 'minus' | 'base'][] = [
    ['Saldo', b.balance, 'base'],
    ...(b.levelBonus ? [[`Bonus level +${b.levelPct}%`, b.levelBonus, 'plus'] as [string, number, 'plus']] : []),
    ...(b.refBonus ? [['Bonus referral', b.refBonus, 'plus'] as [string, number, 'plus']] : []),
    ...(b.platformFee ? [[`Fee platform ${b.feePct}%`, b.platformFee, 'minus'] as [string, number, 'minus']] : []),
    ['Biaya transfer', b.transferFee, 'minus'],
  ];
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={s.backdrop} onPress={busy ? undefined : onClose} accessibilityLabel="Tutup" />
      <View style={s.sheet} accessibilityViewIsModal>
        <View style={s.handle} />
        <Text style={s.title} accessibilityRole="header">Tarik saldo</Text>

        <LinearGradient colors={gradient.card} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={s.hero}>
          <Image source={require('../../../assets/tapp-mark-white.png')} style={s.watermark} accessibilityIgnoresInvertColors />
          <Text style={s.heroLabel}>Kamu terima</Text>
          <Text style={s.heroAmount} numberOfLines={1} adjustsFontSizeToFit>{idr(Math.max(b.net, 0))}</Text>
        </LinearGradient>

        <View style={s.box}>
          {rows.map(([label, v, kind]) => (
            <View key={label} style={s.row}>
              <Text style={s.rowLabel}>{label}</Text>
              <Text style={[s.rowValue, kind === 'plus' && { color: color.success }, kind === 'minus' && { color: color.textSecondary }]}>
                {kind === 'plus' ? '+' : kind === 'minus' ? '−' : ''}{idr(v)}
              </Text>
            </View>
          ))}
          <View style={s.divider} />
          <View style={s.row}>
            <Text style={[s.rowLabel, { color: color.text }]}>Diterima</Text>
            <Text style={[s.rowValue, s.total]}>{idr(Math.max(b.net, 0))}</Text>
          </View>
        </View>

        <View style={s.dest}>
          <ProviderTile provider={method.provider} size={40} />
          <View style={{ flex: 1 }}>
            <Text style={s.destTitle}>{method.provider} {maskAccount(method.account_number)}</Text>
            <Text style={s.destSub} numberOfLines={1}>a.n. {method.account_name}</Text>
          </View>
        </View>

        <View style={s.note}>
          <Feather name="clock" size={14} color={color.blueLight} />
          <Text style={s.noteText}>Dicek & dikirim tim TAPP maks 2x24 jam kerja. Statusnya bisa kamu pantau di halaman Saldo.</Text>
        </View>

        {error ? <View style={{ marginHorizontal: space.xl, marginBottom: space.md }}><Notice tone="error" message={error} /></View> : null}
        <View style={s.actions}>
          <View style={{ flex: 1 }}><Button variant="secondary" label="Batal" onPress={onClose} disabled={busy} /></View>
          <View style={{ flex: 1.5 }}><Button label={`Tarik ${idr(Math.max(b.net, 0))}`} onPress={onConfirm} loading={busy} /></View>
        </View>
      </View>
    </Modal>
  );
}

// Adds n working days (Mon–Fri) to a date.
function addWorkdays(from: Date, n: number) {
  const d = new Date(from);
  while (n > 0) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0 && d.getDay() !== 6) n--; }
  return d;
}

const TRACK: { key: string; label: string; match: PayoutStatus[] }[] = [
  { key: 'req', label: 'Diajukan', match: ['requested'] },
  { key: 'rev', label: 'Dicek tim', match: ['reviewing', 'approved'] },
  { key: 'send', label: 'Dikirim', match: ['processing'] },
  { key: 'paid', label: 'Masuk', match: ['paid'] },
];

// Shown on Saldo while a withdrawal waits for the admin: where it is and when it should land.
export function PayoutTracker({ p }: { p: Payout }) {
  const at = TRACK.findIndex((t) => t.match.includes(p.status));
  const net = p.amount + Number(p.bonus ?? 0) - Number(p.fee ?? 0);
  const eta = addWorkdays(new Date(p.created_at), 2);
  const msg: Record<string, string> = {
    requested: 'Pengajuanmu sudah masuk antrean. Tim TAPP akan mengecek sebentar lagi.',
    reviewing: 'Tim TAPP sedang mengecek klip & saldomu.',
    approved: 'Sudah disetujui, tinggal dikirim ke rekeningmu.',
    processing: 'Dana sedang dikirim ke rekeningmu.',
  };
  return (
    <View style={t.card}>
      <View style={t.head}>
        <View style={t.live}><View style={t.liveDot} /></View>
        <View style={{ flex: 1 }}>
          <Text style={t.kicker}>Pencairan {PAYOUT_STATUS[p.status].label.toLowerCase()}</Text>
          <Text style={t.amount}>{idr(net)}</Text>
        </View>
        <ProviderTile provider={p.payout_method?.provider ?? 'Bank'} size={34} />
      </View>

      <View style={t.steps}>
        {TRACK.map((step, i) => {
          const done = i < at; const now = i === at;
          return (
            <View key={step.key} style={t.step}>
              <View style={t.lineWrap}>
                <View style={[t.line, { opacity: i === 0 ? 0 : 1 }, i <= at && t.lineOn]} />
                <View style={[t.dot, done && t.dotDone, now && t.dotNow]}>
                  {done ? <Feather name="check" size={10} color="#FFFFFF" /> : null}
                </View>
                <View style={[t.line, { opacity: i === TRACK.length - 1 ? 0 : 1 }, i < at && t.lineOn]} />
              </View>
              <Text style={[t.stepLabel, (done || now) && { color: color.text }]}>{step.label}</Text>
            </View>
          );
        })}
      </View>

      <Text style={t.msg}>{msg[p.status] ?? ''}</Text>
      <View style={t.foot}>
        <Feather name="calendar" size={13} color={color.textMuted} />
        <Text style={t.footText}>Diajukan {dateLabel(p.created_at)} · estimasi masuk sebelum {eta.toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'short' })}</Text>
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  backdrop: { ...StyleSheet.absoluteFillObject, backgroundColor: 'rgba(0,0,0,0.65)' },
  sheet: { position: 'absolute', left: 0, right: 0, bottom: 0, alignSelf: 'center', width: '100%', maxWidth: 560,
    backgroundColor: '#121216', borderTopLeftRadius: 28, borderTopRightRadius: 28, borderWidth: 1, borderBottomWidth: 0, borderColor: 'rgba(255,255,255,0.08)',
    paddingBottom: space.xl },
  handle: { alignSelf: 'center', width: 44, height: 5, borderRadius: 3, backgroundColor: 'rgba(255,255,255,0.25)', marginTop: space.md },
  title: { ...type.heading, fontSize: 20, color: color.text, textAlign: 'center', marginVertical: space.lg },
  hero: { marginHorizontal: space.xl, borderRadius: radius.xl, padding: space.xl, gap: 4, overflow: 'hidden' },
  watermark: { position: 'absolute', right: -20, bottom: -26, width: 120, height: 120, opacity: 0.14 },
  heroLabel: { ...type.caption, color: 'rgba(255,255,255,0.82)' },
  heroAmount: { ...type.display, fontSize: 36, lineHeight: 42, color: '#FFFFFF', fontVariant: ['tabular-nums'] },
  box: { marginHorizontal: space.xl, marginTop: space.lg, gap: space.sm },
  row: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  rowLabel: { ...type.body, fontSize: 14, color: color.textSecondary },
  rowValue: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  total: { fontSize: 17 },
  divider: { height: 1, backgroundColor: 'rgba(255,255,255,0.08)', marginVertical: 2 },
  dest: { flexDirection: 'row', alignItems: 'center', gap: space.md, marginHorizontal: space.xl, marginTop: space.lg, padding: space.md,
    borderRadius: radius.md, borderWidth: 1, borderColor: 'rgba(255,255,255,0.08)', backgroundColor: 'rgba(255,255,255,0.03)' },
  destTitle: { ...type.label, color: color.text },
  destSub: { ...type.caption, fontSize: 12, color: color.textMuted },
  note: { flexDirection: 'row', gap: space.sm, marginHorizontal: space.xl, marginTop: space.md, marginBottom: space.lg, alignItems: 'flex-start' },
  noteText: { ...type.caption, fontSize: 12, color: color.textSecondary, flex: 1, lineHeight: 17 },
  actions: { flexDirection: 'row', gap: space.sm, marginHorizontal: space.xl },
});

const t = StyleSheet.create({
  card: { marginTop: space.lg, borderRadius: radius.lg, padding: space.lg, gap: space.md, borderWidth: 1,
    borderColor: 'rgba(117,178,244,0.35)', backgroundColor: 'rgba(12,101,196,0.10)' },
  head: { flexDirection: 'row', alignItems: 'center', gap: space.md },
  live: { width: 22, height: 22, borderRadius: 11, alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(117,178,244,0.18)' },
  liveDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: color.blueLight },
  kicker: { ...type.caption, fontSize: 12, color: color.blueLight },
  amount: { ...type.heading, fontSize: 20, color: color.text, fontVariant: ['tabular-nums'] },
  steps: { flexDirection: 'row' },
  step: { flex: 1, alignItems: 'center', gap: 6 },
  lineWrap: { flexDirection: 'row', alignItems: 'center', alignSelf: 'stretch' },
  line: { flex: 1, height: 2, backgroundColor: 'rgba(255,255,255,0.12)' },
  lineOn: { backgroundColor: color.blueLight },
  dot: { width: 16, height: 16, borderRadius: 8, borderWidth: 2, borderColor: 'rgba(255,255,255,0.2)', backgroundColor: '#121216', alignItems: 'center', justifyContent: 'center' },
  dotDone: { backgroundColor: color.blue, borderColor: color.blue },
  dotNow: { borderColor: color.blueLight, backgroundColor: 'rgba(117,178,244,0.25)' },
  stepLabel: { ...type.caption, fontSize: 11, color: color.textMuted, textAlign: 'center' },
  msg: { ...type.body, fontSize: 13, color: color.textSecondary, lineHeight: 19 },
  foot: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  footText: { ...type.caption, fontSize: 11.5, color: color.textMuted, flex: 1 },
});
