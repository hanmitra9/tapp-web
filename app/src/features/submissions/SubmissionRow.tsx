import { FoundingPill } from '@/components/FoundingBadge';
import FontAwesome6 from '@expo/vector-icons/FontAwesome6';
import Feather from '@expo/vector-icons/Feather';
import { LinearGradient } from 'expo-linear-gradient';
import { Image, Linking, Pressable, StyleSheet, Text, View } from 'react-native';
import { showAlert } from '@/lib/alert';
import { StatusBadge } from '@/components/StatusBadge';
import { ago, idr, num } from '@/lib/format';
import { color, font, radius, space, type } from '@/theme/tokens';
import { platformLabel } from '@/features/creator/options';
import type { MySubmission } from './api';
import { SUBMISSION_STATUS } from './copy';

type Props = {
  s: MySubmission;
  showCampaign?: boolean;
  onResubmit?: () => void;
  onWithdraw?: () => void;
  onDispute?: () => void;
  onSubmitNew?: () => void;   // rejected: post a fixed clip as a new submission
  onPress?: () => void;
};

// 115181 → "115K", 1500 → "1,5K" (short, like the platforms show it).
const k = (n: number) => n >= 1e6 ? `${+(n / 1e6).toFixed(1)}M`.replace('.', ',') : n >= 1e3 ? `${+(n / 1e3).toFixed(n < 1e4 ? 1 : 0)}K`.replace('.', ',') : String(n);

const ICON: Record<string, string> = { tiktok: 'tiktok', instagram: 'instagram', youtube: 'youtube', x: 'x-twitter', facebook: 'facebook' };

// What the bar under the card says, by status.
const BAR: Record<MySubmission['status'], { text: string; fg: string; bg: string }> = {
  pending_review: { text: 'Menunggu Diproses', fg: color.warning, bg: color.warningSoft },
  needs_changes: { text: 'Perlu Revisi', fg: color.warning, bg: color.warningSoft },
  flagged: { text: 'Diperiksa Ulang', fg: color.warning, bg: color.warningSoft },
  approved: { text: 'Diterima · Views Dilacak', fg: color.link, bg: color.accentSoft },
  tracking: { text: 'Diterima · Views Dilacak', fg: color.link, bg: color.accentSoft },
  completed: { text: 'Masuk Saldo', fg: color.success, bg: color.successSoft },
  rejected: { text: 'Ditolak', fg: color.danger, bg: color.dangerSoft },
};

// Rough payout from the views seen so far: only a guide until the team verifies qualified views.
function estimate(s: MySubmission, views: number | null) {
  if (views == null || !s.cpm) return null;
  if (s.min_views_to_qualify && views < s.min_views_to_qualify) return 0;
  const v = (views / 1000) * s.cpm;
  return s.max_earning_per_submission ? Math.min(v, s.max_earning_per_submission) : v;
}

function payout(s: MySubmission, views: number | null): { label: string; value: string; tone: string } {
  if (s.status === 'rejected') return { label: 'Pembayaran', value: '—', tone: color.textMuted };
  if (s.status === 'completed') return { label: 'Masuk Saldo', value: idr(s.earned), tone: color.success };
  if (s.earned > 0) return { label: 'Dibayar', value: idr(s.earned), tone: color.success };
  const e = estimate(s, views);
  if (e == null) return { label: 'Estimasi', value: '—', tone: color.textMuted };
  const reviewing = s.status === 'pending_review' || s.status === 'flagged' || s.status === 'needs_changes';
  if (e === 0) return { label: 'Estimasi', value: 'Belum capai min.', tone: color.textMuted };
  return { label: reviewing ? 'Estimasi · Ditinjau' : 'Estimasi', value: idr(e), tone: reviewing ? color.warning : color.text };
}

// Why the post is held, shown as a banner over the preview.
function alertText(s: MySubmission): string | null {
  if (s.content_state === 'deleted') return 'Video Terdeteksi Dihapus';
  if (s.content_state === 'private') return 'Video Terdeteksi Diprivat';
  if (s.auto_hold_reason) return /bot|spike|lonjak|anomal/i.test(s.auto_hold_reason) ? 'Views Tidak Wajar · Diperiksa' : 'Ditahan Sementara · Diperiksa';
  if (s.status === 'flagged') return 'Ditandai · Diperiksa Ulang';
  return null;
}

export function SubmissionRow({ s, showCampaign, onResubmit, onWithdraw, onDispute, onSubmitNew, onPress }: Props) {
  const st = SUBMISSION_STATUS[s.status];
  const views = s.raw_views ?? s.check_views ?? null;
  const pay = payout(s, views);
  const min = s.min_views_to_qualify ?? 0;
  const reached = views != null && views >= min;
  const reason = ['rejected', 'needs_changes', 'flagged'].includes(s.status) ? s.review_reason : null;
  const alert = alertText(s);
  const bar = BAR[s.status];
  const open = () => Linking.openURL(s.post_url).catch(() => {});
  const when = ago(s.published_at ?? s.created_at);

  // Rejected: nothing left to track, so a compact row (thumb, why, what to do) instead of the full card.
  if (s.status === 'rejected') {
    return (
      <Pressable onPress={onPress} disabled={!onPress} style={({ pressed }) => [styles.card, styles.mini, pressed && { opacity: 0.8 }]}>
        <View style={styles.miniTop}>
          <Pressable onPress={open} accessibilityRole="link" accessibilityLabel={`Buka video di ${platformLabel(s.platform)}`} style={styles.miniThumb}>
            {s.thumb_url ? <Image source={{ uri: s.thumb_url }} style={StyleSheet.absoluteFill} resizeMode="cover" accessibilityIgnoresInvertColors />
              : <LinearGradient colors={['#1B2A44', '#08090D']} style={[StyleSheet.absoluteFill, styles.noThumb]}>
                  <FontAwesome6 name={ICON[s.platform] ?? 'link'} brand size={16} color="rgba(255,255,255,0.35)" />
                </LinearGradient>}
          </Pressable>
          <View style={{ flex: 1, gap: 3 }}>
            <View style={styles.miniHead}>
              <Text style={styles.miniTitle} numberOfLines={1}>{showCampaign ? s.campaign_title : (s.brand_name ?? s.campaign_title)}</Text>
              <View style={styles.miniBadge}><Text style={styles.miniBadgeText}>Ditolak</Text></View>
            </View>
            <Text style={styles.miniMeta} numberOfLines={1}>
              {s.post_author ? `@${s.post_author}` : platformLabel(s.platform)}{when ? ` · ${when}` : ''}{views != null ? ` · ${k(views)} views` : ''}
            </Text>
            {reason ? <Text style={styles.miniReason} numberOfLines={2}>{reason}</Text> : null}
          </View>
        </View>
        {onSubmitNew || onDispute ? (
          <View style={styles.miniActions}>
            {onSubmitNew ? (
              <Pressable onPress={onSubmitNew} accessibilityRole="button" style={({ pressed }) => [styles.miniBtn, pressed && { opacity: 0.8 }]}>
                <Feather name="refresh-cw" size={13} color={color.text} /><Text style={styles.miniBtnText}>Submit klip baru</Text>
              </Pressable>
            ) : null}
            {onDispute ? <Action label="Ajukan keberatan" onPress={onDispute} /> : null}
          </View>
        ) : null}
      </Pressable>
    );
  }

  return (
    <Pressable onPress={onPress} disabled={!onPress} style={({ pressed }) => [styles.card, pressed && { opacity: 0.8 }]}>
      <Pressable onPress={open} accessibilityRole="link" accessibilityLabel={`Buka video di ${platformLabel(s.platform)}`} style={styles.thumb}>
        {s.thumb_url ? (
          <Image source={{ uri: s.thumb_url }} style={StyleSheet.absoluteFill} resizeMode="cover" accessibilityIgnoresInvertColors />
        ) : (
          <LinearGradient colors={['#1B2A44', '#0E1524', '#08090D']} style={StyleSheet.absoluteFill}>
            <View style={styles.noThumb}>
              <FontAwesome6 name={ICON[s.platform] ?? 'link'} brand size={28} color="rgba(255,255,255,0.22)" />
            </View>
          </LinearGradient>
        )}
        <LinearGradient colors={['rgba(0,0,0,0.55)', 'rgba(0,0,0,0)', 'rgba(0,0,0,0)', 'rgba(0,0,0,0.8)']} locations={[0, 0.3, 0.55, 1]} style={StyleSheet.absoluteFill} />

        <View style={styles.topRow}>
          <View style={styles.brand}>
            {s.brand_logo_url ? <Image source={{ uri: s.brand_logo_url }} style={styles.logo} accessibilityIgnoresInvertColors />
              : <View style={[styles.logo, styles.logoFallback]}><Text style={styles.logoText}>{(s.brand_name ?? s.campaign_title).slice(0, 1).toUpperCase()}</Text></View>}
            <Text style={styles.brandName} numberOfLines={1}>{showCampaign ? s.campaign_title : (s.brand_name ?? s.campaign_title)}</Text>
          </View>
          <FontAwesome6 name={ICON[s.platform] ?? 'link'} brand size={18} color="#fff" />
        </View>

        <View style={styles.play}><FontAwesome6 name="play" size={16} color={color.blue} style={{ marginLeft: 3 }} /></View>

        <View style={[styles.bottom, alert ? { bottom: 40 } : null]}>
          <View style={styles.handle}>
            {s.creator_avatar_url ? <Image source={{ uri: s.creator_avatar_url }} style={styles.dot} accessibilityIgnoresInvertColors />
              : <View style={styles.dot}><Text style={styles.dotText}>{(s.post_author ?? platformLabel(s.platform)).slice(0, 1).toUpperCase()}</Text></View>}
            <Text style={styles.handleText} numberOfLines={1}>
              {s.post_author ? `@${s.post_author}` : platformLabel(s.platform)}{when ? <Text style={styles.when}>  •  {when}</Text> : null}
            </Text>
          </View>
          {s.creator_founding ? <View style={{ marginTop: 6 }}><FoundingPill /></View> : null}
        </View>
        {alert ? <View style={styles.alert}><Text style={styles.alertText}>{alert}</Text></View> : null}
      </Pressable>

      <View style={styles.body}>
        <View style={styles.stats}>
          <View style={{ gap: 4 }}>
            <Text style={styles.statLabel}>Views</Text>
            <View style={styles.viewsRow}>
              <FontAwesome6 name="play" size={11} color={color.text} />
              <Text style={styles.statValue}>{views == null ? '—' : num(views)}</Text>
            </View>
          </View>
          <View style={{ gap: 4, alignItems: 'flex-end', flexShrink: 1 }}>
            <Text style={styles.statLabel} numberOfLines={1}>{pay.label}</Text>
            <Text style={[styles.statValue, { color: pay.tone }]} numberOfLines={1}>{pay.value}</Text>
          </View>
        </View>

        <View style={styles.minRow}>
          <View style={{ gap: 6 }}>
            <Text style={styles.statLabel}>Min. Views Campaign</Text>
            <View style={styles.minPill}>
              <Text style={styles.minText}>{views == null ? '—' : k(views)}/{k(min)}</Text>
              {views != null ? <Feather name={reached ? 'check-circle' : 'clock'} size={14} color={reached ? color.success : color.textMuted} /> : null}
            </View>
          </View>
          <StatusBadge label={st.label} tone={st.tone} />
        </View>

        <View style={[styles.bar, { backgroundColor: bar.bg }]}><Text style={[styles.barText, { color: bar.fg }]}>{bar.text}</Text></View>

        {reason ? <Text style={styles.reason}>Catatan: {reason}</Text> : null}
        {s.content_state === 'deleted' || s.content_state === 'private'
          ? <Text style={styles.reason}>Views tidak bisa dilacak sampai postingan publik kembali.</Text> : null}
        {!reason && s.status === 'pending_review' ? <Text style={styles.meta}>{st.note}</Text> : null}

        {onResubmit || onWithdraw || onDispute ? (
          <View style={styles.actions}>
            {onResubmit ? <Action label="Kirim ulang" onPress={onResubmit} /> : null}
            {onDispute ? <Action label="Ajukan keberatan" onPress={onDispute} /> : null}
            {onWithdraw ? <Action label="Tarik submission" danger onPress={() =>
              showAlert('Tarik submission?', 'Dihapus dari campaign. Bisa disubmit ulang.', [
                { text: 'Batal', style: 'cancel' }, { text: 'Tarik', style: 'destructive', onPress: onWithdraw },
              ])} /> : null}
          </View>
        ) : null}
      </View>
    </Pressable>
  );
}

function Action({ label, onPress, danger }: { label: string; onPress: () => void; danger?: boolean }) {
  return <Pressable onPress={onPress} hitSlop={8} accessibilityRole="button"><Text style={[styles.action, danger && { color: color.danger }]}>{label}</Text></Pressable>;
}

const styles = StyleSheet.create({
  card: { marginBottom: space.lg, borderRadius: radius.lg, borderWidth: 1, borderColor: color.border, backgroundColor: color.surface, overflow: 'hidden' },
  thumb: { height: 280, backgroundColor: color.bg, justifyContent: 'center', alignItems: 'center' },
  noThumb: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  topRow: { position: 'absolute', top: space.md, left: space.md, right: space.md, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: space.md },
  brand: { flexDirection: 'row', alignItems: 'center', gap: space.sm, flexShrink: 1 },
  logo: { width: 26, height: 26, borderRadius: 13, backgroundColor: '#fff' },
  logoFallback: { alignItems: 'center', justifyContent: 'center', backgroundColor: color.blue },
  logoText: { fontFamily: font.semibold, fontSize: 12, color: '#fff' },
  brandName: { fontFamily: font.semibold, fontSize: 14, color: '#fff', flexShrink: 1 },
  play: { width: 46, height: 46, borderRadius: 23, backgroundColor: '#fff', alignItems: 'center', justifyContent: 'center' },
  bottom: { position: 'absolute', left: space.md, right: space.md, bottom: space.md },
  handle: { flexDirection: 'row', alignItems: 'center', gap: space.sm },
  dot: { width: 22, height: 22, borderRadius: 11, borderWidth: 1, borderColor: 'rgba(255,255,255,0.6)', backgroundColor: 'rgba(255,255,255,0.9)', alignItems: 'center', justifyContent: 'center' },
  dotText: { fontFamily: font.semibold, fontSize: 10, color: '#111' },
  handleText: { fontFamily: font.medium, fontSize: 13, color: '#fff', flexShrink: 1 },
  when: { fontFamily: font.regular, color: 'rgba(255,255,255,0.7)' },
  alert: { position: 'absolute', left: 0, right: 0, bottom: 0, paddingVertical: 7, backgroundColor: 'rgba(200,30,40,0.92)', alignItems: 'center' },
  alertText: { fontFamily: font.medium, fontSize: 12.5, color: '#fff' },
  body: { padding: space.md, gap: space.md },
  stats: { flexDirection: 'row', justifyContent: 'space-between', gap: space.md, padding: space.md, borderRadius: radius.md, borderWidth: 1, borderColor: color.border, backgroundColor: color.bg },
  statLabel: { ...type.caption, color: color.textSecondary },
  viewsRow: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  statValue: { fontFamily: font.display, fontSize: 19, fontWeight: '700', color: color.text, fontVariant: ['tabular-nums'] },
  minRow: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'flex-end', justifyContent: 'space-between', gap: space.sm },
  minPill: { flexDirection: 'row', alignItems: 'center', gap: 6, alignSelf: 'flex-start', paddingHorizontal: space.md, paddingVertical: 7, borderRadius: radius.sm, backgroundColor: color.bg },
  minText: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  bar: { paddingVertical: space.md, borderRadius: radius.sm, alignItems: 'center' },
  barText: { fontFamily: font.semibold, fontSize: 14 },
  meta: { ...type.caption, color: color.textMuted },
  reason: { ...type.caption, color: color.warning },
  mini: { padding: space.md, gap: space.md },
  miniTop: { flexDirection: 'row', gap: space.md, alignItems: 'flex-start' },
  miniThumb: { width: 54, height: 72, borderRadius: radius.sm, overflow: 'hidden', backgroundColor: color.bg },
  miniHead: { flexDirection: 'row', alignItems: 'center', gap: space.sm },
  miniTitle: { ...type.label, color: color.text, flexShrink: 1 },
  miniBadge: { paddingHorizontal: 8, paddingVertical: 2, borderRadius: radius.pill, backgroundColor: color.dangerSoft },
  miniBadgeText: { fontFamily: font.semibold, fontSize: 11, color: color.danger },
  miniMeta: { ...type.caption, color: color.textMuted },
  miniReason: { ...type.caption, color: color.textSecondary },
  miniActions: { flexDirection: 'row', alignItems: 'center', gap: space.lg, flexWrap: 'wrap' },
  miniBtn: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: space.md, height: 34, borderRadius: radius.pill, borderWidth: 1, borderColor: color.border, backgroundColor: color.bg },
  miniBtnText: { ...type.caption, fontFamily: font.semibold, color: color.text },
  actions: { flexDirection: 'row', gap: space.xl, flexWrap: 'wrap' },
  action: { ...type.label, color: color.link },
});
