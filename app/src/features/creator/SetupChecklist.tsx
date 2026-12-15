import Feather from '@expo/vector-icons/Feather';
import { router, type Href } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { color, radius, space, type, card } from '@/theme/tokens';

export type SetupState = { verified: boolean; payout: boolean; joined: boolean };
type Step = { key: keyof SetupState; title: string; body: string; href: Href };

const STEPS: Step[] = [
  { key: 'verified', title: 'Verifikasi akun sosial', body: 'Pasang kode TAPP di bio. Wajib sebelum submit klip.', href: '/profile/socials' },
  { key: 'payout', title: 'Isi metode pencairan', body: 'Rekening bank atau e-wallet untuk terima bayaran.', href: '/profile/payout' },
  { key: 'joined', title: 'Gabung campaign pertama', body: 'Pilih campaign, posting klip, lalu submit.', href: '/dashboard/campaigns' },
];

// Home card until the account is ready to earn: verified account, payout method, first campaign. Hides when all done.
export function SetupChecklist({ s }: { s: SetupState }) {
  const done = STEPS.filter((x) => s[x.key]).length;
  if (done === STEPS.length) return null;
  const next = STEPS.find((x) => !s[x.key])!;
  return (
    <View style={styles.wrap} {...({ dataSet: { tapp: 'setup' } } as object)}>
      <View style={styles.head}>
        <View style={{ flex: 1 }}>
          <Text style={styles.title}>Siapkan akunmu</Text>
          <Text style={styles.sub}>{done} dari {STEPS.length} selesai</Text>
        </View>
        <View style={styles.track}>{STEPS.map((x) => <View key={x.key} style={[styles.seg, s[x.key] && styles.segOn]} />)}</View>
      </View>
      {STEPS.map((x) => {
        const ok = s[x.key]; const isNext = x === next;
        return (
          <Pressable key={x.key} disabled={ok} onPress={() => router.push(x.href)} accessibilityRole="button"
            accessibilityState={{ disabled: ok, checked: ok }} style={({ pressed }) => [styles.row, pressed && { opacity: 0.75 }]}>
            <View style={[styles.dot, ok && styles.dotOk, isNext && styles.dotNext]}>
              {ok ? <Feather name="check" size={13} color="#04121F" /> : null}
            </View>
            <View style={{ flex: 1 }}>
              <Text style={[styles.rowTitle, ok && styles.rowDone]}>{x.title}</Text>
              {!ok ? <Text style={styles.rowBody}>{x.body}</Text> : null}
            </View>
            {!ok ? <Feather name="chevron-right" size={18} color={isNext ? color.link : color.textMuted} /> : null}
          </Pressable>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { marginTop: space.md, padding: space.lg, gap: space.xs, borderRadius: radius.lg, ...card },
  head: { flexDirection: 'row', alignItems: 'center', gap: space.md, marginBottom: space.xs },
  title: { ...type.heading, color: color.text },
  sub: { ...type.caption, color: color.textMuted, marginTop: 2 },
  track: { flexDirection: 'row', gap: 4 },
  seg: { width: 18, height: 4, borderRadius: 2, backgroundColor: color.border },
  segOn: { backgroundColor: color.link },
  row: { flexDirection: 'row', alignItems: 'center', gap: space.md, paddingVertical: space.sm },
  dot: { width: 22, height: 22, borderRadius: 11, borderWidth: 1.5, borderColor: color.border, alignItems: 'center', justifyContent: 'center' },
  dotNext: { borderColor: color.link },
  dotOk: { backgroundColor: color.link, borderColor: color.link },
  rowTitle: { ...type.label, color: color.text },
  rowDone: { color: color.textMuted, textDecorationLine: 'line-through' },
  rowBody: { ...type.caption, color: color.textSecondary, marginTop: 2 },
});
