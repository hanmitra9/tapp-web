import Feather from '@expo/vector-icons/Feather';
import { router } from 'expo-router';
import { useState, useEffect } from 'react';
import { LinearGradient } from 'expo-linear-gradient';
import { Image, Pressable, RefreshControl, StyleSheet, Text, View } from 'react-native';
import { BarChart } from '@/components/BarChart';
import { TopBar } from '@/components/TopBar';
import { ShareCardSheet } from '@/components/ShareCardSheet';
import { EmptyState } from '@/components/EmptyState';
import { Notice } from '@/components/Notice';
import { Screen } from '@/components/Screen';
import { SkeletonBlock } from '@/components/Skeleton';
import { renderViewsCard, shareRenderedCard, type RenderedCard } from '@/lib/shareCard';
import { showAlert } from '@/lib/alert';
import { compact, idrCompact, num } from '@/lib/format';
import { track } from '@/lib/analytics';
import { useQuery } from '@/lib/useQuery';
import { useAuth } from '@/providers/AuthProvider';
import { color, gradient, radius, space, type, card } from '@/theme/tokens';
import { CAMPAIGN_STATUS } from '@/features/campaigns/copy';
import { fetchCampaignPerf, fetchDaily, totals, trendLabel, type CampaignPerf } from '@/features/performance/api';

const RANGES = ['7', '28', '90'];
const pct = (x: number | null) => (x == null ? '—' : `${(x * 100).toLocaleString('id-ID', { maximumFractionDigits: x < 0.1 ? 1 : 0 })}%`);
const dayLabel = (iso: string, days: number) =>
  new Date(`${iso}T00:00:00`).toLocaleDateString('id-ID', days <= 7 ? { weekday: 'short' } : { day: 'numeric', month: 'short' });

// Analytics in the TAPP look (same language as Saldo): blue hero with the mark, stat tiles, views chart, per-campaign card.
export default function Performance() {
  useEffect(() => { track('performance_viewed'); }, []);
  const { account } = useAuth();
  const [range, setRange] = useState('28');
  const [mode, setMode] = useState<'total' | 'gain'>('total');
  const q = useQuery(async () => {
    const [daily, campaigns] = await Promise.all([fetchDaily(Number(range)), fetchCampaignPerf()]);
    return { daily, campaigns, t: totals(campaigns) };
  }, [range]);
  const d = q.data;
  const days = Number(range);
  const gain = d?.daily.reduce((a, x) => a + x.qualified_gain, 0) ?? 0;
  const week = d?.campaigns.reduce((a, c) => a + c.gain_7d, 0) ?? 0;
  let run = 0;
  const points = (d?.daily ?? []).map((x) => {
    run += x.qualified_gain;
    return { key: x.day, value: mode === 'total' ? run : x.qualified_gain, label: dayLabel(x.day, days) };
  });

  const [shareCard, setShareCard] = useState<RenderedCard | null>(null);
  const [saving, setSaving] = useState(false);
  async function openCard() {
    if (!d?.t.qualifiedViews) { showAlert('Belum ada views', 'Kartu muncul setelah klipmu punya qualified views.'); return; }
    setSaving(true);
    try {
      setShareCard(await renderViewsCard({ views: d.t.qualifiedViews, campaign: 'Semua campaign', from: null, to: new Date().toISOString(),
        name: account?.fullName ?? account?.username ?? 'TAPP', avatarUrl: account?.avatarUrl ?? null }));
    } catch { /* card rendering is best effort */ } finally { setSaving(false); }
  }
  function closeCard() { if (shareCard) URL.revokeObjectURL(shareCard.url); setShareCard(null); }

  return (
    <Screen refreshControl={<RefreshControl refreshing={q.refreshing} onRefresh={q.refresh} tintColor={color.blue} />}>
      <TopBar title="Performa" back />
      {q.error && !d ? <View style={{ marginBottom: space.md }}><Notice tone="error" message={q.error} /></View> : null}

      <LinearGradient colors={gradient.card} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={styles.hero}>
        <Image source={require('../../assets/tapp-mark-white.png')} style={styles.watermark} accessibilityIgnoresInvertColors />
        <View style={styles.heroTop}>
          <Text style={styles.heroLabel}>Total views</Text>
          <Pressable onPress={openCard} disabled={saving} accessibilityRole="button" accessibilityLabel="Simpan kartu views" hitSlop={8}
            style={({ pressed }) => [styles.glassBtn, pressed && { opacity: 0.7 }]}>
            <Feather name={saving ? 'loader' : 'download'} size={16} color="#FFFFFF" />
          </Pressable>
        </View>
        {d ? <Text style={styles.heroValue} numberOfLines={1} adjustsFontSizeToFit>{num(d.t.rawViews)} <Text style={styles.heroUnit}>Views</Text></Text> : <View style={styles.heroSkeleton} />}
        {d ? (
          <View style={styles.chips}>
            <Text style={styles.chip}>{num(d.t.qualifiedViews)} qualified</Text>
            {d.t.qualificationRate != null ? <Text style={styles.chip}>{pct(d.t.qualificationRate)} lolos verifikasi</Text> : null}
            {week > 0 ? <Text style={styles.chip}>+{compact(week)} minggu ini</Text> : null}
          </View>
        ) : null}
      </LinearGradient>

      <View style={styles.tiles}>
        <Tile icon="flag" label="Campaign" value={d?.t.campaigns} unit="Campaign" tint={color.blueLight} soft={color.accentSoft} />
        <Tile icon="video" label="Total video" value={d?.t.posts} unit="Video" tint="#B18CFF" soft="rgba(177,140,255,0.14)" />
        <Tile icon="check-circle" label="Diterima" value={d?.t.approvedPosts} unit="Video" tint={color.success} soft={color.successSoft} />
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Analitik views</Text>
        <View style={styles.chartBar}>
          <View style={styles.seg}>
            {(['total', 'gain'] as const).map((m) => (
              <Pressable key={m} onPress={() => setMode(m)} accessibilityRole="tab" accessibilityState={{ selected: mode === m }}
                style={[styles.segBtn, mode === m && styles.segOn]}>
                <Text style={[styles.segText, mode === m && styles.segTextOn]}>{m === 'total' ? 'Total' : 'Kenaikan'}</Text>
              </Pressable>
            ))}
          </View>
          <View style={styles.seg}>
            {RANGES.map((r) => (
              <Pressable key={r} onPress={() => setRange(r)} accessibilityRole="tab" accessibilityState={{ selected: range === r }}
                style={[styles.segBtn, range === r && styles.segOn]}>
                <Text style={[styles.segText, range === r && styles.segTextOn]}>{r}H</Text>
              </Pressable>
            ))}
          </View>
        </View>
        {!d ? <SkeletonBlock width="100%" height={220} /> : (
          <>
            <View style={{ gap: 2 }}>
              <Text style={styles.chartValue}>+{num(gain)}</Text>
              <Text style={styles.chartSub}>qualified views baru · {days} hari terakhir</Text>
            </View>
            <BarChart data={points} height={170} format={(v) => compact(v)} summary={`${num(gain)} qualified views baru dalam ${days} hari terakhir`} />
          </>
        )}
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>Per campaign</Text>
        {d && !d.campaigns.length ? (
          <EmptyState title="Belum ada data performa" body="Muncul setelah klipmu dilacak."
            action={{ label: 'Cari campaign', onPress: () => router.navigate('/dashboard/campaigns') }} />
        ) : null}
        {d?.campaigns.map((c, i) => <CampaignRow key={c.campaign_id} c={c} first={i === 0} />)}
      </View>

      <ShareCardSheet card={shareCard} onClose={closeCard} title="Total views" body="Simpan atau bagikan ke story."
        onShare={async () => { if (shareCard) await shareRenderedCard(shareCard).catch(() => {}); }} />
    </Screen>
  );
}

function Tile({ icon, label, value, unit, tint, soft }: { icon: 'flag' | 'video' | 'check-circle'; label: string; value: number | undefined; unit: string; tint: string; soft: string }) {
  return (
    <View style={styles.tile}>
      <View style={styles.tileHead}>
        <View style={[styles.tileIcon, { backgroundColor: soft }]}><Feather name={icon} size={13} color={tint} /></View>
        <Text style={styles.tileLabel} numberOfLines={1}>{label}</Text>
      </View>
      <Text style={styles.tileValue} numberOfLines={1}>{value == null ? '—' : num(value)} <Text style={styles.tileUnit}>{unit}</Text></Text>
    </View>
  );
}

function CampaignRow({ c, first }: { c: CampaignPerf; first: boolean }) {
  const t = trendLabel(c.gain_7d, c.gain_prev_7d);
  const icon = t?.tone === 'up' ? 'trending-up' : t?.tone === 'down' ? 'trending-down' : 'minus';
  const tint = t?.tone === 'up' ? color.success : t?.tone === 'down' ? color.danger : color.textMuted;
  const soft = t?.tone === 'up' ? color.successSoft : t?.tone === 'down' ? color.dangerSoft : 'rgba(255,255,255,0.06)';
  const initial = (c.brand_name ?? c.title).trim().charAt(0).toUpperCase();
  return (
    <Pressable onPress={() => router.push({ pathname: '/workspace/[id]', params: { id: c.campaign_id } })}
      style={({ pressed }) => [styles.row, !first && styles.rowDivider, pressed && { opacity: 0.6 }]} accessibilityRole="button">
      <View style={styles.rowHead}>
        <View style={styles.badge}><Text style={styles.badgeText}>{initial}</Text></View>
        <View style={{ flex: 1 }}>
          <Text style={styles.rowTitle} numberOfLines={1}>{c.title}</Text>
          <Text style={styles.rowMeta}>{[c.brand_name, CAMPAIGN_STATUS[c.campaign_status as keyof typeof CAMPAIGN_STATUS] ?? c.campaign_status].filter(Boolean).join(' · ')}</Text>
        </View>
        <Feather name="chevron-right" size={18} color={color.textMuted} />
      </View>
      <View style={styles.rowStats}>
        <Mini label="Klip" value={`${c.approved_posts}/${c.posts}`} />
        <Mini label="Views" value={compact(c.raw_views)} />
        <Mini label="Qualified" value={compact(c.qualified_views)} />
        <Mini label="Penghasilan" value={idrCompact(c.earned)} strong />
      </View>
      {t ? (
        <View style={[styles.trend, { backgroundColor: soft }]}>
          <Feather name={icon} size={12} color={tint} />
          <Text style={[styles.trendText, { color: tint }]}>{t.text}</Text>
        </View>
      ) : null}
    </Pressable>
  );
}
function Mini({ label, value, strong }: { label: string; value: string; strong?: boolean }) {
  return (
    <View style={{ flex: strong ? 1.5 : 1, gap: 2 }}>
      <Text style={[styles.miniValue, strong && { color: color.blueLight }]} numberOfLines={1} adjustsFontSizeToFit>{value}</Text>
      <Text style={styles.miniLabel}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  hero: { borderRadius: radius.xl, padding: space.xl, gap: space.sm, overflow: 'hidden', minHeight: 168, marginTop: space.md },
  watermark: { position: 'absolute', right: -24, bottom: -28, width: 150, height: 150, opacity: 0.14 },
  heroTop: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  heroLabel: { ...type.caption, color: 'rgba(255,255,255,0.82)' },
  glassBtn: { width: 36, height: 36, borderRadius: 18, alignItems: 'center', justifyContent: 'center',
    backgroundColor: 'rgba(255,255,255,0.14)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.18)' },
  heroValue: { ...type.display, fontSize: 40, lineHeight: 46, color: '#FFFFFF', fontVariant: ['tabular-nums'] },
  heroUnit: { ...type.heading, color: 'rgba(255,255,255,0.82)' },
  heroSkeleton: { height: 46, width: '60%', borderRadius: radius.sm, backgroundColor: 'rgba(255,255,255,0.12)' },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: space.sm, marginTop: space.xs },
  chip: { ...type.caption, fontSize: 12, color: '#FFFFFF', backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)',
    paddingHorizontal: 10, paddingVertical: 3, borderRadius: radius.pill, overflow: 'hidden', fontVariant: ['tabular-nums'] },
  tiles: { flexDirection: 'row', gap: space.sm, marginTop: space.sm },
  tile: { flex: 1, ...card, borderRadius: radius.lg, padding: space.md, gap: space.lg, justifyContent: 'space-between' },
  tileHead: { alignItems: 'flex-start', gap: 8 },
  tileIcon: { width: 24, height: 24, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  tileValue: { ...type.heading, fontSize: 22, color: color.text, fontVariant: ['tabular-nums'] },
  tileLabel: { ...type.caption, fontSize: 12, color: color.textSecondary },
  tileUnit: { ...type.caption, fontSize: 12, color: color.textMuted },
  card: { ...card, borderRadius: radius.lg, padding: space.lg, marginTop: space.lg, gap: space.md },
  cardTitle: { ...type.heading, color: color.text },
  chartBar: { flexDirection: 'row', justifyContent: 'space-between', gap: space.sm },
  seg: { flexDirection: 'row', backgroundColor: color.bg, borderRadius: radius.sm, padding: 3, gap: 2 },
  segBtn: { paddingHorizontal: 10, height: 30, borderRadius: 8, alignItems: 'center', justifyContent: 'center' },
  segOn: { backgroundColor: color.surfaceRaised },
  segText: { ...type.caption, fontSize: 12, color: color.textMuted },
  segTextOn: { color: color.text, fontFamily: type.label.fontFamily },
  chartValue: { ...type.title, fontSize: 24, color: color.text, fontVariant: ['tabular-nums'] },
  chartSub: { ...type.caption, color: color.textMuted },
  row: { paddingVertical: space.md, gap: space.md },
  rowDivider: { borderTopWidth: 1, borderTopColor: color.border },
  rowHead: { flexDirection: 'row', alignItems: 'center', gap: space.md },
  badge: { width: 36, height: 36, borderRadius: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: color.accentSoft },
  badgeText: { ...type.label, color: color.blueLight },
  rowTitle: { ...type.label, color: color.text },
  rowMeta: { ...type.caption, fontSize: 12, color: color.textMuted },
  rowStats: { flexDirection: 'row', gap: 6, backgroundColor: color.bg, borderRadius: radius.md, paddingVertical: space.sm, paddingHorizontal: space.md },
  miniValue: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  miniLabel: { ...type.caption, fontSize: 11, color: color.textMuted },
  trend: { flexDirection: 'row', alignItems: 'center', gap: 5, alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 4, borderRadius: radius.pill },
  trendText: { ...type.caption, fontSize: 12, fontFamily: type.label.fontFamily },
});

