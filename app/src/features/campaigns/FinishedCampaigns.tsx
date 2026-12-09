import { Image, ScrollView, StyleSheet, Text, View } from 'react-native';
import { supabase } from '@/lib/supabase';
import { useQuery } from '@/lib/useQuery';
import { cpmLabel } from '@/lib/format';
import { platformLabel, type Platform } from '@/features/creator/options';
import { categoryLabel } from './copy';
import { card, color, radius, space, type } from '@/theme/tokens';

// "Campaign selesai" (0085): brands that already ran a campaign on TAPP. Portfolio only: no spend or result numbers.
type Finished = { id: string; title: string; brand_name: string; brand_logo: string | null; category: string; cpm: number;
  platforms: string[]; banner_url: string | null; ended_at: string | null };
async function fetchFinished(): Promise<Finished[]> {
  const { data, error } = await supabase.rpc('public_finished_campaigns');
  if (error) throw error;
  return ((data ?? []) as Finished[]).map((x) => ({ ...x, cpm: Number(x.cpm ?? 0) }));
}

export function FinishedCampaigns() {
  const q = useQuery(fetchFinished, []);
  if (!q.data?.length) return null;
  return (
    <View style={styles.wrap}>
      <Text style={styles.title} accessibilityRole="header">Campaign selesai</Text>
      <Text style={styles.sub}>Brand yang sudah menjalankan campaign bersama creator TAPP.</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: space.md, paddingVertical: space.sm }}>
        {q.data.map((k) => (
          <View key={k.id} style={styles.card} accessibilityLabel={`${k.title} oleh ${k.brand_name}, selesai`}>
            <View style={styles.media}>
              {k.banner_url ? <Image source={{ uri: k.banner_url }} style={StyleSheet.absoluteFill} resizeMode="cover" /> : null}
              <View style={styles.done}><Text style={styles.doneText}>✓ Selesai</Text></View>
            </View>
            <View style={styles.body}>
              <View style={styles.brandRow}>
                {k.brand_logo ? <Image source={{ uri: k.brand_logo }} style={styles.logo} /> : null}
                <Text style={styles.brand} numberOfLines={1}>{k.brand_name}</Text>
              </View>
              <Text style={styles.name} numberOfLines={2}>{k.title}</Text>
              <Text style={styles.meta} numberOfLines={1}>{cpmLabel(k.cpm)} · {categoryLabel(k.category)}</Text>
              <Text style={styles.meta} numberOfLines={1}>{k.platforms.map((p) => platformLabel(p as Platform)).join(', ')}</Text>
              <View style={styles.budRow}><Text style={styles.meta}>Budget tersisa</Text><Text style={styles.budVal}>0%</Text></View>
              <View style={styles.track} />
            </View>
          </View>
        ))}
      </ScrollView>
    </View>
  );
}
const styles = StyleSheet.create({
  wrap: { marginTop: space.xxl, gap: 4 },
  title: { ...type.heading, color: color.text },
  sub: { ...type.caption, color: color.textMuted, marginBottom: space.sm },
  card: { width: 260, borderRadius: radius.lg, overflow: 'hidden', ...card },
  media: { height: 130, backgroundColor: color.surfaceRaised },
  done: { position: 'absolute', right: 10, top: 10, paddingHorizontal: 10, paddingVertical: 4, borderRadius: 999,
    backgroundColor: 'rgba(5,10,20,.75)', borderWidth: 1, borderColor: 'rgba(52,208,122,.5)' },
  doneText: { ...type.caption, fontSize: 12, color: color.success, fontWeight: '700' },
  body: { padding: space.md, gap: 4 },
  brandRow: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  logo: { width: 18, height: 18, borderRadius: 5, backgroundColor: '#fff' },
  brand: { ...type.caption, color: color.textSecondary, flex: 1 },
  name: { ...type.label, color: color.text },
  meta: { ...type.caption, color: color.textMuted },
  budRow: { flexDirection: 'row', justifyContent: 'space-between', marginTop: space.xs },
  budVal: { ...type.caption, color: color.text, fontWeight: '600' },
  track: { height: 4, borderRadius: 2, backgroundColor: color.surfaceRaised },
});
