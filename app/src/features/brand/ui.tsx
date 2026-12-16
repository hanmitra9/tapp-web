import { LinearGradient } from 'expo-linear-gradient';
import type { ReactNode } from 'react';
import { Image, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { SkeletonBlock } from '@/components/Skeleton';
import { idr, idrCompact } from '@/lib/format';
import { color, gradient, radius, space, type, card } from '@/theme/tokens';

// Ringkasan hero: budget left on one side, effective CPM against the agreed CPM on the other. Stacks on phones.
export function Overview({ budget, spent, effectiveCpm, agreedCpm }: { budget: number | null; spent: number; effectiveCpm: number | null; agreedCpm: number | null }) {
  const { width } = useWindowDimensions();
  const wide = width >= 720;
  const used = budget ? Math.min(1, spent / budget) : 0;
  const ratio = effectiveCpm != null && agreedCpm ? Math.min(1, effectiveCpm / agreedCpm) : null;
  const saving = ratio != null ? Math.round((1 - ratio) * 100) : null;
  return (
    <View style={[styles.ov, wide && styles.ovWide]}>
      <LinearGradient colors={gradient.card} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={[styles.ovBudget, wide && { flex: 1.25 }]} {...({ dataSet: { tapp: 'balance' } } as object)}>
        <View style={styles.heroTop}>
          <Text style={styles.heroLabel}>Sisa budget</Text>
          <Image source={require('../../../assets/tapp-mark-white.png')} style={styles.heroMark} accessibilityIgnoresInvertColors />
        </View>
        {budget == null ? <View style={styles.heroSkeleton} /> : (
          <Text style={styles.heroAmount} numberOfLines={1} adjustsFontSizeToFit>{idr(Math.max(budget - spent, 0))}</Text>
        )}
        <View style={styles.heroTrack}><View style={[styles.heroFill, { width: `${Math.max(used * 100, 1)}%` }]} /></View>
        <View style={styles.heroRow}>
          <Text style={styles.heroCap}>Terpakai {idr(spent)}</Text>
          <Text style={styles.heroCap}>{Math.round(used * 100)}% dari {budget == null ? '—' : idrCompact(budget)}</Text>
        </View>
      </LinearGradient>
      <View style={[styles.ovCell, wide && { flex: 1 }]}>
        <Text style={styles.ovLabel}>Effective CPM</Text>
        {budget == null ? <SkeletonBlock width="55%" height={40} /> : (
          <Text style={styles.ovAmount} numberOfLines={1} adjustsFontSizeToFit>{effectiveCpm == null ? '—' : idr(effectiveCpm)}</Text>
        )}
        <Text style={styles.ovCap}>per 1.000 views hashtag campaign</Text>
        {ratio != null ? (
          <View style={styles.cmp}>
            <View style={styles.cmpRow}>
              <View style={styles.cmpTrack}><View style={[styles.cmpFill, { width: `${Math.max(ratio * 100, 2)}%` }]} /></View>
              <Text style={styles.cmpVal}>{idr(effectiveCpm!)}</Text>
            </View>
            <View style={styles.cmpRow}>
              <View style={styles.cmpTrack}><View style={[styles.cmpFill, styles.cmpAgreed]} /></View>
              <Text style={[styles.cmpVal, { color: color.textMuted }]}>{idr(agreedCpm!)}</Text>
            </View>
            <Text style={styles.ovCap}>{saving! > 0 ? <><Text style={styles.ovCapStrong}>{saving}% lebih murah</Text> dari CPM yang disepakati</> : 'Sama dengan CPM yang disepakati'}</Text>
          </View>
        ) : null}
      </View>
    </View>
  );
}

// Four secondary numbers in one card, split by hairlines (2×2 on phones).
export function StatStrip({ items }: { items: { label: string; value: string | null; note?: string }[] }) {
  const { width } = useWindowDimensions();
  const cols = width >= 720 ? items.length : 2;
  return (
    <View style={styles.strip}>
      {items.map((it, i) => (
        <View key={it.label} style={[styles.stat, { flexBasis: `${100 / cols}%` },
          i % cols !== 0 && styles.statL, i >= cols && styles.statT]}>
          <Text style={styles.ovLabel} numberOfLines={1}>{it.label}</Text>
          {it.value == null ? <SkeletonBlock width="60%" height={24} /> : <Text style={styles.statValue} numberOfLines={1} adjustsFontSizeToFit>{it.value}</Text>}
          {it.note ? <Text style={styles.statNote} numberOfLines={1}>{it.note}</Text> : null}
        </View>
      ))}
    </View>
  );
}

export function Section({ title, right, children }: { title: string; right?: ReactNode; children: ReactNode }) {
  return (
    <View style={styles.section}>
      <View style={styles.sectionHead}><Text style={styles.sectionTitle}>{title}</Text>{right}</View>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  ov: { marginTop: space.xl, ...card, borderRadius: radius.xl, overflow: 'hidden' },
  ovWide: { flexDirection: 'row' },
  ovBudget: { padding: space.xl, gap: space.md, justifyContent: 'center', overflow: 'hidden', position: 'relative' },
  ovCell: { gap: space.sm, padding: space.xl, justifyContent: 'center' },
  ovAmount: { ...type.display, fontSize: 36, lineHeight: 42, color: color.text, fontVariant: ['tabular-nums'] },
  ovLabel: { ...type.caption, fontSize: 12, letterSpacing: 0.3, color: color.textSecondary },
  ovCap: { ...type.caption, fontSize: 12, color: color.textMuted, fontVariant: ['tabular-nums'] },
  ovCapStrong: { color: color.text, fontFamily: type.label.fontFamily },
  cmp: { gap: 6, marginTop: space.xs },
  cmpRow: { flexDirection: 'row', alignItems: 'center', gap: space.md },
  cmpTrack: { flex: 1, height: 4, borderRadius: 2, backgroundColor: 'rgba(255,255,255,0.05)', overflow: 'hidden' },
  cmpFill: { height: 4, borderRadius: 2, backgroundColor: color.blueLight },
  cmpAgreed: { width: '100%', backgroundColor: 'rgba(255,255,255,0.22)' },
  cmpVal: { ...type.caption, fontSize: 12, width: 64, textAlign: 'right', color: color.text, fontVariant: ['tabular-nums'] },
  strip: { marginTop: space.sm, ...card, borderRadius: radius.lg, flexDirection: 'row', flexWrap: 'wrap', overflow: 'hidden' },
  stat: { paddingVertical: space.lg, paddingHorizontal: space.lg, gap: 4 },
  statL: { borderLeftWidth: 1, borderLeftColor: color.border },
  statT: { borderTopWidth: 1, borderTopColor: color.border },
  statValue: { ...type.metric, fontSize: 22, lineHeight: 28, letterSpacing: -0.4, color: color.text },
  statNote: { ...type.caption, fontSize: 11, color: color.textMuted },
  heroTop: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  heroLabel: { ...type.caption, color: 'rgba(255,255,255,0.82)' },
  heroMark: { width: 26, height: 26 },
  heroAmount: { ...type.display, fontSize: 38, lineHeight: 44, color: '#FFFFFF', fontVariant: ['tabular-nums'] },
  heroSkeleton: { height: 44, width: '60%', borderRadius: radius.sm, backgroundColor: 'rgba(255,255,255,0.12)' },
  heroTrack: { height: 6, borderRadius: 3, backgroundColor: 'rgba(255,255,255,0.18)', overflow: 'hidden' },
  heroFill: { height: 6, borderRadius: 3, backgroundColor: '#FFFFFF' },
  heroRow: { flexDirection: 'row', justifyContent: 'space-between', gap: space.md },
  heroCap: { ...type.caption, fontSize: 12, color: 'rgba(255,255,255,0.8)', fontVariant: ['tabular-nums'] },
  section: { marginTop: space.xxl, gap: space.md },
  sectionHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: space.md },
  sectionTitle: { ...type.heading, color: color.text },
});
