import { router } from 'expo-router';
import { useCallback, useState } from 'react';
import Feather from '@expo/vector-icons/Feather';
import { Linking, Pressable, RefreshControl, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { BarChart } from '@/components/BarChart';
import { EmptyState } from '@/components/EmptyState';
import { Notice } from '@/components/Notice';
import { Screen } from '@/components/Screen';
import { SkeletonBlock } from '@/components/Skeleton';
import { ago, compact, greeting, idr, num } from '@/lib/format';
import { useAutoRefresh } from '@/lib/useAutoRefresh';
import { useQuery } from '@/lib/useQuery';
import { Announcements } from '@/features/announcements/Announcements';
import { Overview, Section, StatStrip } from '@/features/brand/ui';
import { color, space, type, card, radius } from '@/theme/tokens';
import { fetchBrandCampaigns, fetchBrandDaily, fetchHashtagTotals, fetchMyBrands, totals, BRAND_WA, HASHTAG_PLATFORM } from '@/features/brand/api';
import { BrandCampaignRow } from '@/features/brand/BrandCampaignRow';

const RANGES = [{ value: '7', label: '7 hari' }, { value: '30', label: '30 hari' }, { value: '90', label: '90 hari' }];
const dayLabel = (iso: string) => new Date(`${iso}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' });

// Brand home: budget left and effective CPM, the secondary numbers, the daily trend, then campaigns.
export default function BrandHome() {
  const [range, setRange] = useState('30');
  const q = useQuery(async () => {
    const [brands, campaigns, tags] = await Promise.all([fetchMyBrands(), fetchBrandCampaigns(), fetchHashtagTotals().catch(() => null)]);
    return { brands, campaigns, tags, t: totals(campaigns) };
  }, []);
  const daily = useQuery(() => fetchBrandDaily(null, Number(range)), [range]);
  const reloadAll = useCallback(async () => { await Promise.all([q.reload(), daily.reload()]); }, [q.reload, daily.reload]);
  useAutoRefresh(reloadAll);   // keeps the numbers fresh while the page is open
  const d = q.data;
  const gain = daily.data?.reduce((a, x) => a + x.qualified_gain, 0) ?? 0;
  const name = d?.brands.map((b) => b.name).join(', ');
  const updated = ago(d?.t.lastMetricsAt ?? null);
  const { width } = useWindowDimensions();

  return (
    <Screen inTabs refreshControl={<RefreshControl refreshing={q.refreshing} onRefresh={async () => { await q.refresh(); await daily.refresh(); }} tintColor={color.blue} />}>
      <View style={styles.head}>
        <View style={{ flex: 1, minWidth: 0 }}>
          <Text style={styles.hello}>{greeting()}{updated ? ` · diperbarui ${updated}` : ''}</Text>
          <Text style={styles.title} accessibilityRole="header" numberOfLines={1}>{name ?? ' '}</Text>
        </View>
        <Pressable onPress={() => void Linking.openURL(BRAND_WA).catch(() => {})} accessibilityRole="button" accessibilityLabel="Chat account manager"
          style={({ pressed }) => [styles.am, pressed && { opacity: 0.8 }]}>
          <Feather name="message-circle" size={16} color={color.text} />
          {width >= 520 ? <Text style={styles.amText}>Account manager</Text> : null}
        </Pressable>
      </View>
      {q.error && !d ? <Notice tone="error" message={q.error} /> : null}
      <Announcements style={{ marginTop: space.md }} />

      <Overview budget={d ? d.t.budget : null} spent={d?.t.spent ?? 0} effectiveCpm={d?.t.effectiveCpm ?? null} agreedCpm={d?.t.agreedCpm ?? null} />

      <StatStrip items={[
        { label: 'Views terverifikasi', value: d ? compact(d.t.qualified) : null, note: d && d.t.pending > 0 ? `+${compact(d.t.pending)} sedang dicek` : 'dibayar ke kreator' },
        { label: 'Views hashtag', value: d ? (d.tags ? compact(d.tags.views) : '—') : null, note: d?.tags ? d.tags.tags.map((t) => `#${t}`).join(' ') : 'belum ada data' },
        { label: 'Video hashtag', value: d ? (d.tags ? num(d.tags.videos) : '—') : null, note: d?.tags ? d.tags.platforms.map((p) => HASHTAG_PLATFORM[p] ?? p).join(' + ') : 'belum ada data' },
        { label: 'Kreator', value: d ? num(d.t.creators) : null, note: d ? `${d.t.active} campaign aktif` : undefined },
      ]} />

      <Section title="Views harian" right={
        <View style={styles.ranges} accessibilityRole="tablist">
          {RANGES.map((r) => (
            <Pressable key={r.value} onPress={() => setRange(r.value)} accessibilityRole="tab" accessibilityState={{ selected: r.value === range }}
              style={[styles.range, r.value === range && styles.rangeOn]}>
              <Text style={[styles.rangeText, r.value === range && styles.rangeTextOn]}>{r.label}</Text>
            </Pressable>
          ))}
        </View>}>
        <View style={styles.chartCard}>
          {!daily.data ? <SkeletonBlock width="100%" height={200} /> : gain > 0 ? (
            <>
              <View style={styles.chartHead}>
                <View>
                  <Text style={styles.ovLabel}>Views baru</Text>
                  <Text style={styles.big}>+{num(gain)}</Text>
                </View>
                <View style={{ alignItems: 'flex-end' }}>
                  <Text style={styles.ovLabel}>Biaya periode ini</Text>
                  <Text style={styles.bigSm}>{idr(daily.data.reduce((a, x) => a + x.spend, 0))}</Text>
                </View>
              </View>
              <BarChart data={daily.data.map((x) => ({ key: x.day, value: x.qualified_gain, label: dayLabel(x.day) }))}
                format={(v) => `+${compact(v)}`} summary={`${num(gain)} views dalam ${range} hari terakhir`} />
            </>
          ) : <Text style={styles.muted}>Belum ada views baru di periode ini.</Text>}
        </View>
      </Section>

      <Section title="Campaign" right={d && d.campaigns.length > 3 ? <Text style={styles.link} onPress={() => router.navigate('/brand/campaigns')}>Lihat semua</Text> : null}>
        {d && !d.campaigns.length ? <EmptyState title="Belum ada campaign" body="Hubungi account manager untuk mulai." /> : null}
        {d?.campaigns.slice(0, 3).map((c) => <BrandCampaignRow key={c.id} c={c} hashtagVideos={d.tags?.byCampaign[c.id]?.videos ?? null} />)}
      </Section>
    </Screen>
  );
}

const styles = StyleSheet.create({
  head: { flexDirection: 'row', alignItems: 'flex-end', gap: space.md },
  hello: { ...type.caption, color: color.textMuted },
  title: { ...type.title, color: color.text, marginTop: 2 },
  am: { height: 40, minWidth: 40, paddingHorizontal: space.md, borderRadius: radius.pill, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8,
    borderWidth: 1, borderColor: color.borderStrong, backgroundColor: 'rgba(255,255,255,0.03)' },
  amText: { ...type.label, color: color.text },
  ovLabel: { ...type.caption, fontSize: 12, letterSpacing: 0.3, color: color.textSecondary },
  chartCard: { ...card, borderRadius: radius.lg, padding: space.xl, gap: space.lg },
  chartHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-end', gap: space.md },
  big: { ...type.metric, fontSize: 28, lineHeight: 34, color: color.text, marginTop: 2 },
  bigSm: { ...type.metric, fontSize: 18, lineHeight: 24, color: color.textSecondary, marginTop: 2 },
  ranges: { flexDirection: 'row', gap: 2, padding: 3, borderRadius: radius.pill, borderWidth: 1, borderColor: color.border },
  range: { paddingHorizontal: 12, height: 30, borderRadius: radius.pill, alignItems: 'center', justifyContent: 'center' },
  rangeOn: { backgroundColor: color.surfaceRaised },
  rangeText: { ...type.caption, fontSize: 12, color: color.textMuted },
  rangeTextOn: { color: color.text, fontFamily: type.label.fontFamily },
  muted: { ...type.body, color: color.textMuted },
  link: { ...type.label, color: color.link, fontSize: 14 },
});
