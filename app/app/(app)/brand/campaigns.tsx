import { RefreshControl, StyleSheet, View } from 'react-native';
import { EmptyState } from '@/components/EmptyState';
import { Header } from '@/components/Header';
import { Notice } from '@/components/Notice';
import { Screen } from '@/components/Screen';
import { CardSkeleton } from '@/components/Skeleton';
import { useQuery } from '@/lib/useQuery';
import { color, space } from '@/theme/tokens';
import { fetchBrandCampaigns, fetchHashtagTotals } from '@/features/brand/api';
import { BrandCampaignRow } from '@/features/brand/BrandCampaignRow';

export default function BrandCampaigns() {
  const q = useQuery(fetchBrandCampaigns, []);
  const tags = useQuery(() => fetchHashtagTotals().catch(() => null), []);
  return (
    <Screen inTabs refreshControl={<RefreshControl refreshing={q.refreshing} onRefresh={async () => { await Promise.all([q.refresh(), tags.refresh()]); }} tintColor={color.blue} />}>
      <Header title="Campaign" back={false} />
      {q.error && !q.data ? <Notice tone="error" message={q.error} /> : null}
      <View style={styles.list}>
        {!q.data && !q.error ? [0, 1].map((i) => <CardSkeleton key={i} />) : null}
        {q.data && !q.data.length ? <EmptyState title="Belum ada campaign" body="Hubungi account manager untuk mulai." /> : null}
        {q.data?.map((c) => <BrandCampaignRow key={c.id} c={c} hashtagVideos={tags.data?.byCampaign[c.id]?.videos ?? null} />)}
      </View>
    </Screen>
  );
}
const styles = StyleSheet.create({ list: { gap: space.md } });
