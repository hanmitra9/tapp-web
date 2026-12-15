import type React from 'react';
import Feather from '@expo/vector-icons/Feather';
import { router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Linking, Pressable, RefreshControl, ScrollView, StyleSheet, Text, View } from 'react-native';
import { Button } from '@/components/Button';
import { EmptyState } from '@/components/EmptyState';
import { Header } from '@/components/Header';
import { LoadState } from '@/components/LoadState';
import { Notice } from '@/components/Notice';
import { Screen } from '@/components/Screen';
import { errorMessage } from '@/lib/errors';
import { compact, cpmLabel, deadlineLabel, idr, idrCompact } from '@/lib/format';
import { useQuery } from '@/lib/useQuery';
import { useAuth } from '@/providers/AuthProvider';
import { color, radius, space, type, card } from '@/theme/tokens';
import { web } from '@/theme/web';
import { assetLink, fetchAssets, fetchCampaign, type Asset, type CampaignDetail } from '@/features/campaigns/api';
import { CAMPAIGN_STATUS } from '@/features/campaigns/copy';
import { fetchMySubmissions, withdrawSubmission } from '@/features/submissions/api';
import { SubmissionRow } from '@/features/submissions/SubmissionRow';
import { ShareCardSheet } from '@/components/ShareCardSheet';
import { GuideCard, GuideSheet, guideSteps } from '@/features/campaigns/GuideSheet';
import { logEvent, track } from '@/lib/analytics';
import { renderViewsCard, shareRenderedCard, type RenderedCard } from '@/lib/shareCard';

// Why the creator can't submit right now (null = can submit). Mirrors check_submission on the server.
function submitBlock(c: CampaignDetail, accountStatus: string | undefined): string | null {
  if (c.membership?.status !== 'joined') return 'Kamu sudah keluar dari campaign ini.';
  if (accountStatus !== 'active') return 'Akun belum aktif.';
  if (c.status === 'paused') return 'Campaign dijeda sementara.';
  if (c.status !== 'active') return `Campaign ${CAMPAIGN_STATUS[c.status].toLowerCase()}. Submission baru ditutup.`;
  const dl = c.submission_deadline;
  if (dl && new Date(dl) < new Date()) return 'Batas waktu submission sudah lewat.';
  if (c.remaining <= 0) return 'Budget campaign sudah habis.';
  return null;
}

export default function Workspace() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { account } = useAuth();
  const q = useQuery(async () => {
    const c = await fetchCampaign(id);
    const joined = c.membership?.status === 'joined';
    const [assets, subs] = await Promise.all([joined ? fetchAssets(id) : Promise.resolve([] as Asset[]), fetchMySubmissions(id)]);
    return { c, assets, subs };
  }, [id]);
  const [error, setError] = useState<string | null>(null);
  const [card, setCard] = useState<RenderedCard | null>(null);
  // The guide opens by itself on the first visit to a campaign's workspace.
  const seenKey = `tapp:guide:${id}`;
  const [guide, setGuide] = useState(() => { try { return !globalThis.localStorage?.getItem(seenKey); } catch { return false; } });
  const closeGuide = () => { setGuide(false); try { globalThis.localStorage?.setItem(seenKey, '1'); } catch { /* storage off */ } };
  const [making, setMaking] = useState(false);
  const [tab, setTab] = useState<SubTab>('all');
  const [rowW, setRowW] = useState(0);

  if (!q.data) return <Screen scroll={false}><Header title="Workspace" /><LoadState error={q.error} onRetry={q.reload} /></Screen>;
  const { c, assets, subs } = q.data;
  const block = submitBlock(c, account?.status);
  const totals = subs.reduce((t, s) => ({ q: t.q + s.qualified_views, e: t.e + s.earned }), { q: 0, e: 0 });
  const dl = deadlineLabel(c.submission_deadline ?? c.ends_at);
  const submit = (resubmit?: string) => router.push({ pathname: '/submit/[campaignId]', params: resubmit ? { campaignId: c.id, resubmit } : { campaignId: c.id } });

  async function openCard() {
    setMaking(true); setError(null);
    try {
      setCard(await renderViewsCard({ views: totals.q, campaign: c.title, from: c.membership?.joined_at ?? null, to: new Date().toISOString(),
        name: account?.fullName ?? account?.username ?? 'TAPP', avatarUrl: account?.avatarUrl ?? null }));
    } catch (e) { setError(errorMessage(e)); }
    finally { setMaking(false); }
  }
  function closeCard() { if (card) URL.revokeObjectURL(card.url); setCard(null); }
  async function shareCard() {
    if (!card) return;
    try { await shareRenderedCard(card); track('views_card_shared', { campaign: c.id }); } catch (e) { setError(errorMessage(e)); }
  }

  async function withdraw(sid: string) {
    setError(null);
    try { await withdrawSubmission(sid); await q.reload(); } catch (e) { setError(errorMessage(e)); }
  }

  return (
    <Screen
      refreshControl={<RefreshControl refreshing={q.refreshing} onRefresh={q.refresh} tintColor={color.blue} />}
      footer={block ? <Text style={styles.block}>{block}</Text> : <Button label="Submit Klip" onPress={() => router.push({ pathname: '/take/[id]', params: { id: c.id } })} />}
    >
      <Header title="" />
      <View style={styles.wHero} {...web('art')}>
        <Text style={styles.wBrand}>{c.brand.name} · {CAMPAIGN_STATUS[c.status]}</Text>
        <Text style={styles.wTitle} accessibilityRole="header" numberOfLines={2}>{c.title}</Text>
        <Text style={styles.wMeta}>{c.content_type === 'challenge' ? `Challenge · hadiah ${idr(c.challenge?.prize_pool ?? 0)}` : cpmLabel(c.cpm)}{dl ? ` · ${dl}` : ''}</Text>
        <View style={styles.wStats}>
          <Stat label="Klip" value={String(subs.length)} />
          <Stat label="Qualified views" value={compact(totals.q)} />
          <Stat label="Penghasilan" value={idrCompact(totals.e)} />
        </View>
      </View>
      {error ? <View style={styles.gap}><Notice tone="error" message={error} /></View> : null}

      {totals.q > 0 ? (
        <Pressable onPress={openCard} disabled={making} style={({ pressed }) => [styles.shareRow, pressed && { opacity: 0.7 }]} accessibilityRole="button">
          <Feather name="share" size={16} color={color.link} />
          <Text style={styles.link}>{making ? 'Membuat kartu…' : 'Bagikan pencapaianmu'}</Text>
        </Pressable>
      ) : null}
      <ShareCardSheet card={card} onClose={closeCard} onShare={shareCard} title="Qualified views"
        body={`Views terverifikasi di ${c.title}. Simpan atau bagikan ke story.`} />


      <View style={styles.section}><GuideCard count={guideSteps(c, assets.length).length} onPress={() => setGuide(true)} /></View>
      <GuideSheet c={c} assetCount={assets.length} visible={guide} onClose={closeGuide}
        onMore={() => { closeGuide(); router.push({ pathname: '/campaign/[id]', params: { id: c.id } }); }} />

      <Section title="Konten sumber">
        {assets.length ? assets.map((a) => <AssetRow key={a.id} a={a} campaignId={c.id} />) : <Text style={styles.muted}>Brand belum menambahkan konten sumber.</Text>}
      </Section>

      <Section title="Submission kamu">
        {subs.length > 1 ? <SubTabs subs={subs} tab={tab} onChange={setTab} /> : null}
        {subs.length ? (() => {
          // Cards slide sideways (like a reel shelf); the next card peeks in so it reads as swipeable.
          const shown = subs.filter((s) => inTab(s.status, tab));
          const cardW = shown.length > 1 ? Math.min(340, Math.max(240, rowW - 56)) : Math.min(420, rowW || 340);
          return (
            <View onLayout={(e) => setRowW(e.nativeEvent.layout.width)}>
              {shown.length ? (
                <ScrollView key={tab} horizontal showsHorizontalScrollIndicator={false} decelerationRate="fast" snapToInterval={cardW + space.md}
                  snapToAlignment="start" style={styles.shelf} {...web('shelf')} contentContainerStyle={{ gap: space.md }}>
                  {shown.map((s) => (
                    <View key={s.id} style={{ width: cardW }} {...web('snap')}>
                      <SubmissionRow s={s}
                        onResubmit={s.status === 'needs_changes' && !block ? () => submit(s.id) : undefined}
                        onSubmitNew={s.status === 'rejected' && !block ? () => router.push({ pathname: '/take/[id]', params: { id: c.id } }) : undefined}
                        onWithdraw={s.status === 'pending_review' || s.status === 'needs_changes' ? () => withdraw(s.id) : undefined}
                        onDispute={s.status === 'rejected' || s.status === 'flagged'
                          ? () => router.push({ pathname: '/dispute', params: { submission: s.id, reason: s.review_reason ?? '' } }) : undefined} />
                    </View>
                  ))}
                </ScrollView>
              ) : <Text style={styles.muted}>Belum ada submission di sini.</Text>}
            </View>
          );
        })() : (
          <EmptyState title="Belum ada submission" body={block ? 'Submission belum bisa dikirim saat ini.' : 'Posting klip, lalu submit di sini.'} />
        )}
      </Section>
    </Screen>
  );
}

type SubTab = 'all' | 'pending' | 'approved';
const inTab = (st: string, t: SubTab) => t === 'all'
  || (t === 'pending' ? ['pending_review', 'needs_changes', 'flagged'].includes(st) : ['approved', 'tracking', 'completed'].includes(st));
function SubTabs({ subs, tab, onChange }: { subs: { status: string }[]; tab: SubTab; onChange: (t: SubTab) => void }) {
  const tabs: [SubTab, string][] = [['all', 'Semua'], ['pending', 'Pending'], ['approved', 'Diterima']];
  return (
    <View style={styles.tabs} accessibilityRole="tablist">
      {tabs.map(([k, label]) => {
        const on = tab === k;
        const n = subs.filter((s) => inTab(s.status, k)).length;
        return (
          <Pressable key={k} onPress={() => onChange(k)} accessibilityRole="tab" accessibilityState={{ selected: on }} style={[styles.tab, on && styles.tabOn]}>
            <Text style={[styles.tabText, on && { color: color.text }]}>{label}</Text>
            <View style={[styles.tabCount, on && { borderColor: color.text }]}><Text style={[styles.tabCountText, on && { color: color.text }]}>{n}</Text></View>
          </Pressable>
        );
      })}
    </View>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return <View style={styles.wStat}><Text style={styles.wStatValue} numberOfLines={1} adjustsFontSizeToFit>{value}</Text><Text style={styles.wStatLabel}>{label}</Text></View>;
}
function Section({ title, action, children }: { title: string; action?: { label: string; onPress: () => void }; children: React.ReactNode }) {
  return (
    <View style={styles.section}>
      <View style={styles.sectionHead}>
        <Text style={styles.sectionTitle} accessibilityRole="header">{title}</Text>
        {action ? <Pressable onPress={action.onPress} hitSlop={10}><Text style={styles.link}>{action.label}</Text></Pressable> : null}
      </View>
      {children}
    </View>
  );
}
function AssetRow({ a, campaignId }: { a: Asset; campaignId: string }) {
  const [err, setErr] = useState<string | null>(null);
  const icon = a.kind === 'video' ? 'film' : a.kind === 'audio' ? 'headphones' : a.kind === 'image' ? 'image' : a.kind === 'document' ? 'file-text' : 'link';
  return (
    <Pressable accessibilityRole="link" style={({ pressed }) => [styles.asset, pressed && { backgroundColor: color.surface }]}
      onPress={async () => {
        setErr(null);
        try { const url = await assetLink(a); if (url) { logEvent('source_downloaded', { campaign_id: campaignId, where: 'workspace' }); await Linking.openURL(url); } else setErr('File tidak tersedia.'); }
        catch (e) { setErr(errorMessage(e)); }
      }}>
      <Feather name={icon} size={18} color={color.blue} />
      <View style={{ flex: 1 }}>
        <Text style={styles.assetTitle}>{a.title}</Text>
        {err ? <Text style={styles.assetErr}>{err}</Text> : null}
      </View>
      <Feather name="download" size={16} color={color.textMuted} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  shelf: { marginHorizontal: -2, paddingHorizontal: 2 },
  tabs: { flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: color.border, marginBottom: space.lg },
  tab: { flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 6, paddingVertical: space.md, borderBottomWidth: 2, borderBottomColor: 'transparent', marginBottom: -1 },
  tabOn: { borderBottomColor: color.blue },
  tabText: { ...type.label, color: color.textMuted },
  tabCount: { minWidth: 20, paddingHorizontal: 6, borderRadius: 10, borderWidth: 1, borderColor: color.borderStrong, alignItems: 'center' },
  tabCountText: { ...type.caption, color: color.textMuted, fontVariant: ['tabular-nums'] },
  wHero: { borderRadius: radius.xl, padding: space.xl, gap: 4, overflow: 'hidden', backgroundColor: color.blueDeep },
  wBrand: { ...type.caption, color: 'rgba(255,255,255,0.78)' },
  wTitle: { ...type.title, color: '#FFFFFF', maxWidth: '85%' },
  wMeta: { ...type.caption, color: 'rgba(255,255,255,0.78)' },
  wStats: { flexDirection: 'row', gap: space.sm, marginTop: space.lg },
  wStat: { flex: 1, padding: space.md, gap: 2, borderRadius: radius.md, backgroundColor: 'rgba(5,10,20,0.45)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.12)' },
  wStatValue: { ...type.label, fontSize: 15, color: '#FFFFFF', fontVariant: ['tabular-nums'] },
  wStatLabel: { ...type.caption, fontSize: 11, color: 'rgba(255,255,255,0.7)' },
  shareRow: { flexDirection: 'row', alignItems: 'center', gap: space.sm, marginTop: space.md, alignSelf: 'flex-start', paddingVertical: space.xs },
  brand: { ...type.label, color: color.textSecondary, marginTop: -space.xl },
  title: { ...type.title, color: color.text, marginTop: space.xs },
  meta: { ...type.caption, color: color.textMuted, marginTop: space.xs, fontVariant: ['tabular-nums'] },
  gap: { marginTop: space.lg },
  stats: { flexDirection: 'row', marginTop: space.xl, gap: space.sm },
  stat: { flex: 1, padding: space.md, gap: 4, ...card, borderRadius: radius.md },
  statValue: { ...type.heading, color: color.text, fontVariant: ['tabular-nums'] },
  statLabel: { ...type.caption, color: color.textMuted },
  section: { marginTop: space.xxl, gap: space.md },
  sectionHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' },
  sectionTitle: { ...type.heading, color: color.text },
  link: { ...type.label, color: color.link },
  step: { flexDirection: 'row', gap: space.md },
  stepNum: { ...type.label, color: color.link, width: 14, fontVariant: ['tabular-nums'] },
  bullet: { ...type.body, color: color.link, width: 14 },
  stepText: { ...type.body, color: color.text, flex: 1 },
  muted: { ...type.body, color: color.textMuted },
  asset: { flexDirection: 'row', alignItems: 'center', gap: space.md, padding: space.lg, borderWidth: 1, borderColor: color.border, borderRadius: radius.md },
  assetTitle: { ...type.label, color: color.text },
  assetErr: { ...type.caption, color: color.danger },
  block: { ...type.caption, color: color.textSecondary, textAlign: 'center', paddingVertical: space.md },
});
