import Feather from '@expo/vector-icons/Feather';
import { router, useLocalSearchParams } from 'expo-router';
import { useCallback, useState } from 'react';
import { Linking, Pressable, RefreshControl, StyleSheet, Text, View } from 'react-native';
import { BarChart } from '@/components/BarChart';
import { Header } from '@/components/Header';
import { LoadState } from '@/components/LoadState';
import { Screen } from '@/components/Screen';
import { Segmented } from '@/components/Segmented';
import { SkeletonBlock } from '@/components/Skeleton';
import { StatusBadge } from '@/components/StatusBadge';
import { compact, dateLabel, idr, num } from '@/lib/format';
import { useAutoRefresh } from '@/lib/useAutoRefresh';
import { useQuery } from '@/lib/useQuery';
import { CostCard, HashtagReach, ViewsBreakdown } from '@/features/brand/ReportParts';
import { ForecastCard } from '@/features/brand/Forecast';
import { Overview, Section, StatStrip } from '@/features/brand/ui';
import { web } from '@/theme/web';
import { color, radius, space, type, card } from '@/theme/tokens';
import { BRAND_STATUS, CLIP_STATUS, fetchBrandCampaigns, fetchBrandDaily, fetchBrandSubmissions, fetchHashtagStats, fetchPlatformBreakdown,
  type Clip, HASHTAG_PLATFORM, hashtagNow } from '@/features/brand/api';
import { platformLabel, type Platform } from '@/features/creator/options';

const TABS = [{ value: 'detail', label: 'Detail' }, { value: 'stats', label: 'Analitik' }, { value: 'clips', label: 'Klip' }];
const RANGES = [{ value: '7', label: '7 hari' }, { value: '30', label: '30 hari' }, { value: '90', label: '90 hari' }];
const dayLabel = (iso: string) => new Date(`${iso}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' });
const handle = (k: Clip) => `@${k.creator_username ?? 'kreator'}`;

// Brand report for one campaign, in three tabs: Detail, Analitik, Klip. Read-only.
export default function BrandCampaignReport() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const [tab, setTab] = useState('detail');
  const [range, setRange] = useState('30');
  const q = useQuery(async () => {
    const [all, platforms, subs, tags] = await Promise.all([fetchBrandCampaigns(), fetchPlatformBreakdown(id), fetchBrandSubmissions(id), fetchHashtagStats(id)]);
    const c = all.find((x) => x.id === id);
    if (!c) throw { code: 'campaign_not_found' };
    return { c, platforms, subs, tags };
  }, [id]);
  const daily = useQuery(() => fetchBrandDaily(id, Number(range)), [id, range]);
  const reloadAll = useCallback(async () => { await Promise.all([q.reload(), daily.reload()]); }, [q.reload, daily.reload]);
  useAutoRefresh(reloadAll);   // keeps the numbers fresh while the page is open

  if (!q.data) return <Screen scroll={false}><Header title="Campaign" /><LoadState error={q.error} onRetry={q.reload} /></Screen>;
  const { c, platforms, tags } = q.data;
  // Hashtag views and videos: latest reading per platform, summed (same basis as the effective CPM).
  const hash = hashtagNow(tags);
  const hashViews = hash.views;
  const st = BRAND_STATUS[c.status];
  const gain = daily.data?.reduce((a, x) => a + x.qualified_gain, 0) ?? 0;
  const top = [...q.data.subs].filter((k) => CLIP_STATUS[k.status]?.group === 'ok').sort((a, b) => b.qualified_views - a.qualified_views);
  const funnel = [{ l: 'Kreator', v: c.creators_joined }, { l: 'Disubmit', v: c.submissions }, { l: 'Disetujui', v: c.approved }];
  const fmax = Math.max(1, ...funnel.map((f) => f.v));

  return (
    <Screen refreshControl={<RefreshControl refreshing={q.refreshing} onRefresh={async () => { await q.refresh(); await daily.refresh(); }} tintColor={color.blue} />}>
      <Header title="" />
      <View style={styles.headRow}>
        <Text style={styles.brand}>{c.brand_name}</Text>
        <StatusBadge label={st.label} tone={st.tone} />
      </View>
      <Text style={styles.title} accessibilityRole="header">{c.title}</Text>
      <Text style={styles.meta}>{idr(c.cpm)} / 1K views · {c.platforms.map((p) => platformLabel(p as Platform)).join(', ')}
        {c.submission_deadline ? ` · s/d ${dateLabel(c.submission_deadline)}` : ''}</Text>

      <View style={{ marginTop: space.lg }}><Segmented options={TABS} value={tab} onChange={setTab} /></View>

      {tab === 'detail' ? (
        <>
          <Overview budget={c.budget} spent={c.spent} effectiveCpm={c.effective_cpm} agreedCpm={c.cpm || null} />
          <StatStrip items={[
            { label: 'Views terverifikasi', value: compact(c.qualified_views), note: c.pending_views > 0 ? `+${compact(c.pending_views)} sedang dicek` : 'dibayar ke kreator' },
            { label: 'Views hashtag', value: tags.length ? compact(hashViews) : '—', note: tags.length ? `#${tags.at(-1)!.hashtag}` : 'belum ada data' },
            { label: 'Video hashtag', value: tags.length ? num(hash.videos) : '—', note: tags.length ? hash.latest.map((t) => HASHTAG_PLATFORM[t.platform] ?? t.platform).join(' + ') : 'belum ada data' },
            { label: 'Kreator', value: num(c.creators_joined), note: 'ikut campaign ini' },
          ]} />
          <ForecastCard campaignId={c.id} currentViews={hashViews} />
          <Section title="Biaya">
            <CostCard spent={c.spent} fee={c.platform_fee} feePct={c.fee_pct} total={c.total_cost} effectiveCpm={c.effective_cpm} cpm={c.cpm} />
          </Section>
        </>
      ) : null}

      {tab === 'stats' ? (
        <>
          <Section title="Views harian">
            <View style={styles.box}>
              <Segmented options={RANGES} value={range} onChange={setRange} />
              {!daily.data ? <SkeletonBlock width="100%" height={180} /> : gain > 0 ? (
                <>
                  <Text style={styles.big}>+{compact(gain)} <Text style={styles.bigUnit}>views · {idr(daily.data.reduce((a, x) => a + x.spend, 0))}</Text></Text>
                  <BarChart data={daily.data.map((x) => ({ key: x.day, value: x.qualified_gain, label: dayLabel(x.day) }))}
                    format={(v) => `+${compact(v)}`} summary={`${num(gain)} views dalam ${range} hari`} />
                </>
              ) : <Text style={styles.muted}>Belum ada views baru.</Text>}
            </View>
          </Section>
          <Section title="Validasi views">
            <ViewsBreakdown raw={c.raw_views} qualified={c.qualified_views} pending={c.pending_views} excluded={c.excluded_views} />
          </Section>
          <Section title="Funnel">
            <View style={styles.box}>
              {funnel.map((f, i) => (
                <View key={f.l} style={styles.funnelRow}>
                  <Text style={styles.funnelLabel}>{f.l}</Text>
                  <View style={styles.funnelTrack} {...web('track')}><View style={[styles.funnelFill, { width: `${Math.max((f.v / fmax) * 100, 2)}%` }]} {...web('seg-q')} /></View>
                  <Text style={styles.funnelValue}>{num(f.v)}</Text>
                  <Text style={styles.funnelPct}>{i === 2 && funnel[1]!.v ? `${Math.round((f.v / funnel[1]!.v) * 100)}%` : ''}</Text>
                </View>
              ))}
            </View>
          </Section>
          {platforms.length ? (
            <Section title="Per platform">
              <View style={styles.box}>
                {platforms.map((p, i) => (
                  <View key={p.platform} style={[styles.platRow, i === platforms.length - 1 && { borderBottomWidth: 0 }]}>
                    <Text style={styles.platName}>{platformLabel(p.platform as Platform)}</Text>
                    <Text style={styles.platMeta}>{p.approved} video · {compact(p.qualified_views)} views</Text>
                    <Text style={styles.platSpend}>{idr(p.earned)}</Text>
                  </View>
                ))}
              </View>
            </Section>
          ) : null}
          {tags.length ? <Section title="Hashtag"><HashtagReach stats={tags} /></Section> : null}
        </>
      ) : null}

      {tab === 'clips' ? (
        <Section title="Klip terbaik" right={top.length ? (
          <Pressable onPress={() => router.push({ pathname: '/brand-clips/[id]', params: { id } })} hitSlop={8} accessibilityRole="link">
            <Text style={styles.more}>Pakai untuk iklan</Text>
          </Pressable>
        ) : null}>
          {!top.length ? <Text style={styles.muted}>Belum ada klip disetujui.</Text> : null}
          <View style={{ gap: space.sm }}>
            {top.slice(0, 10).map((k, i) => (
              <Pressable key={k.submission_id} onPress={() => Linking.openURL(k.post_url).catch(() => {})} accessibilityRole="link"
                style={({ pressed }) => [styles.row, pressed && { opacity: 0.7 }]}>
                <Text style={[styles.rank, i < 3 && { color: color.link }]}>{i + 1}</Text>
                <View style={{ flex: 1, gap: 2 }}>
                  <Text style={styles.rowTitle}>{handle(k)}</Text>
                  <Text style={styles.cap}>{platformLabel(k.platform as Platform)} · {compact(k.qualified_views)} views</Text>
                </View>
                <Text style={styles.platSpend}>{idr(k.spend)}</Text>
                <Feather name="arrow-up-right" size={15} color={color.textMuted} />
              </Pressable>
            ))}
          </View>
        </Section>
      ) : null}
    </Screen>
  );
}

const styles = StyleSheet.create({
  headRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: -space.xl },
  brand: { ...type.label, color: color.textSecondary },
  title: { ...type.title, color: color.text, marginTop: space.xs },
  meta: { ...type.caption, color: color.textMuted, marginTop: space.xs },
  box: { ...card, borderRadius: radius.lg, padding: space.lg, gap: space.md },
  big: { ...type.metric, fontSize: 24, color: color.text },
  bigUnit: { ...type.caption, color: color.textMuted },
  cap: { ...type.caption, color: color.textMuted, fontVariant: ['tabular-nums'] },
  muted: { ...type.body, color: color.textMuted },
  more: { ...type.label, color: color.link, fontSize: 14 },
  funnelRow: { flexDirection: 'row', alignItems: 'center', gap: space.md },
  funnelLabel: { ...type.caption, color: color.textSecondary, width: 84 },
  funnelTrack: { flex: 1, height: 10, borderRadius: 5, backgroundColor: color.surfaceRaised, overflow: 'hidden' },
  funnelFill: { height: 10, borderRadius: 5, backgroundColor: color.blue },
  funnelValue: { ...type.label, color: color.text, width: 44, textAlign: 'right', fontVariant: ['tabular-nums'] },
  funnelPct: { ...type.caption, color: color.textMuted, width: 38, textAlign: 'right', fontVariant: ['tabular-nums'] },
  platRow: { flexDirection: 'row', alignItems: 'center', gap: space.md, paddingBottom: space.md, borderBottomWidth: 1, borderBottomColor: color.border },
  platName: { ...type.label, color: color.text, width: 84 },
  platMeta: { ...type.caption, color: color.textMuted, flex: 1 },
  platSpend: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  row: { flexDirection: 'row', alignItems: 'center', gap: space.md, padding: space.md, borderRadius: radius.lg, ...card },
  rowTitle: { ...type.label, color: color.text },
  rank: { ...type.heading, color: color.textMuted, width: 22, textAlign: 'center', fontVariant: ['tabular-nums'] },
});
