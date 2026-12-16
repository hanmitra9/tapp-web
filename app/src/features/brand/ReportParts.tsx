import { StyleSheet, Text, View } from 'react-native';
import { dateLabel, idr, num } from '@/lib/format';
import { web } from '@/theme/web';
import { HASHTAG_PLATFORM, hashtagNow, type HashtagStat } from './api';
import { color, radius, space, type, card } from '@/theme/tokens';

// Where every raw view went: qualified (paid) + waiting for verification + not counted.
export function ViewsBreakdown({ raw, qualified, pending, excluded }: { raw: number; qualified: number; pending: number; excluded: number }) {
  const total = Math.max(raw, qualified + pending + excluded, 1);
  const seg = [
    { k: 'Qualified (dibayar)', v: qualified, t: 'seg-q', c: color.blue, note: 'Lolos verifikasi. Hanya ini yang ditagih.' },
    { k: 'Menunggu verifikasi', v: pending, t: 'seg-p', c: '#E8B65A', note: 'Masuk setelah verifikasi terakhir.' },
    { k: 'Tidak dihitung', v: excluded, t: 'seg-x', c: color.borderStrong, note: 'Di bawah minimum, ditolak, atau tidak wajar (bot).' },
  ];
  return (
    <View style={styles.card}>
      <View style={styles.cardHead}>
        <Text style={styles.cap}>Views mentah</Text>
        <Text style={styles.big}>{num(raw)}</Text>
      </View>
      <View style={styles.bar} {...web('track')}>
        {seg.map((s) => (s.v > 0 ? <View key={s.k} style={{ flex: s.v / total, backgroundColor: s.c, borderRadius: 6 }} {...web(s.t)} /> : null))}
      </View>
      {seg.map((s) => (
        <View key={s.k} style={styles.legendRow}>
          <View style={[styles.sw, { backgroundColor: s.c }]} {...web(s.t)} />
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={styles.legendTitle}>{s.k}</Text>
            <Text style={styles.cap}>{s.note}</Text>
          </View>
          <View style={{ alignItems: 'flex-end' }}>
            <Text style={styles.legendValue}>{num(s.v)}</Text>
            <Text style={styles.cap}>{raw ? `${Math.round((s.v / total) * 100)}%` : '—'}</Text>
          </View>
        </View>
      ))}
    </View>
  );
}

// What the campaign actually cost, and the effective CPM against the agreed CPM.
export function CostCard({ spent, fee, feePct, total, effectiveCpm, cpm }: { spent: number; fee: number; feePct: number; total: number; effectiveCpm: number | null; cpm?: number }) {
  const saving = cpm && effectiveCpm != null && cpm > 0 ? Math.round((1 - effectiveCpm / cpm) * 100) : null;
  return (
    <View style={styles.card}>
      <View style={styles.cardHead}>
        <Text style={styles.cap}>Total biaya</Text>
        <Text style={styles.big}>{idr(total)}</Text>
      </View>
      <Row label="Biaya views" value={idr(spent)} />
      {feePct > 0 ? <Row label={`Fee kerjasama ${num(feePct)}%`} value={idr(fee)} /> : null}
      <View style={styles.cpmRow}>
        <View style={styles.cpmBox}>
          <Text style={styles.cap}>Effective CPM</Text>
          <Text style={[styles.cpmValue, { color: color.success }]}>{effectiveCpm == null ? '—' : idr(effectiveCpm)}</Text>
          <Text style={styles.cap}>per 1K views hashtag</Text>
        </View>
        {cpm ? (
          <View style={styles.cpmBox}>
            <Text style={styles.cap}>CPM asli</Text>
            <Text style={styles.cpmValue}>{idr(cpm)}</Text>
            <Text style={styles.cap}>per 1K views lolos</Text>
          </View>
        ) : null}
      </View>
      {saving != null && saving > 0 ? (
        <Text style={styles.cap}>{saving}% lebih hemat dari CPM asli. Views tidak lolos tidak dibayar.</Text>
      ) : null}
    </View>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return <View style={styles.row}><Text style={styles.rowLabel}>{label}</Text><Text style={styles.rowValue}>{value}</Text></View>;
}

const styles = StyleSheet.create({
  card: { ...card, borderRadius: radius.lg, padding: space.lg, gap: space.md },
  cardHead: { gap: 2 },
  big: { ...type.metric, fontSize: 26, color: color.text },
  cap: { ...type.caption, color: color.textMuted, fontVariant: ['tabular-nums'] },
  bar: { flexDirection: 'row', height: 12, borderRadius: 6, overflow: 'hidden', backgroundColor: color.surfaceRaised, gap: 3, padding: 0 },
  legendRow: { flexDirection: 'row', alignItems: 'flex-start', gap: space.md },
  sw: { width: 10, height: 10, borderRadius: 5, marginTop: 4 },
  legendTitle: { ...type.label, color: color.text },
  legendValue: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  row: { flexDirection: 'row', justifyContent: 'space-between', gap: space.md, paddingVertical: space.sm, borderBottomWidth: 1, borderBottomColor: color.border },
  rowLabel: { ...type.caption, color: color.textSecondary, flex: 1 },
  rowValue: { ...type.label, color: color.text, fontVariant: ['tabular-nums'] },
  cpmRow: { flexDirection: 'row', gap: space.sm },
  cpmBox: { flex: 1, padding: space.md, borderRadius: radius.md, backgroundColor: color.bg, gap: 2 },
  cpmValue: { ...type.metric, fontSize: 20, lineHeight: 26, color: color.text },
});

// Hashtag reach: each platform's own totals for the campaign hashtag (all videos using it, also outside TAPP),
// summed over TikTok + YouTube, with growth since the first reading per platform.
export function HashtagReach({ stats }: { stats: HashtagStat[] }) {
  const { latest, views, videos } = hashtagNow(stats);
  if (!latest.length) return null;
  const grow = (a: number, b: number) => (b > a ? `+${num(b - a)}` : null);
  const tag = latest.at(-1)!.hashtag;
  return (
    <View style={styles.card}>
      <View style={styles.cardHead}>
        <Text style={styles.cap}>#{tag} · {num(videos)} video</Text>
        <Text style={styles.big}>{num(views)} views</Text>
      </View>
      {latest.map((last) => {
        const first = stats.find((t) => t.platform === last.platform)!;
        const g = [grow(first.video_count, last.video_count) && `${grow(first.video_count, last.video_count)} video`,
          grow(first.view_count, last.view_count) && `${grow(first.view_count, last.view_count)} views`].filter(Boolean).join(' · ');
        return (
          <View key={last.platform} style={styles.row}>
            <View style={{ flex: 1, gap: 2 }}>
              <Text style={styles.legendTitle}>{HASHTAG_PLATFORM[last.platform] ?? last.platform}</Text>
              <Text style={styles.cap}>{g || 'Belum ada tambahan'} sejak {dateLabel(first.captured_at)}</Text>
            </View>
            <View style={{ alignItems: 'flex-end', gap: 2 }}>
              <Text style={styles.rowValue}>{num(last.view_count)} views</Text>
              <Text style={styles.cap}>{num(last.video_count)} video</Text>
            </View>
          </View>
        );
      })}
      <Text style={styles.cap}>Semua video dengan hashtag ini di TikTok dan YouTube. Instagram tidak menampilkan views hashtag. Update tiap 6 jam.</Text>
    </View>
  );
}
