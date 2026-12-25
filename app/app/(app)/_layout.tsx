import { Stack, usePathname } from 'expo-router';
import { BrandSidebar, DesktopSidebar, SideMenuProvider } from '@/components/SideMenu';
import { View } from 'react-native';
import { useLayout } from '@/lib/useLayout';
import { useEffect } from 'react';
import { claimPendingReferral } from '@/features/referral/api';
import { LoadState } from '@/components/LoadState';
import { Screen } from '@/components/Screen';
import { useAuth } from '@/providers/AuthProvider';
import { color } from '@/theme/tokens';

export default function AppLayout() {
  const { account, accountError, refreshAccount } = useAuth();
  const { isWide } = useLayout();
  const path = usePathname();
  const role = account?.role;
  useEffect(() => { if (role === 'creator') claimPendingReferral().catch(() => {}); }, [role]);
  if (!account) {
    return <Screen scroll={false}>
      <LoadState error={accountError ? 'Gagal memuat akun. Periksa koneksi internet.' : null} onRetry={refreshAccount} />
    </Screen>;
  }
  // Two homes: brand accounts get the read-only brand portal, everyone else the creator app.
  const isBrand = account.role === 'brand';
  const needsOnboarding = !isBrand && !account.onboarded && account.status === 'pending';
  const creator = !isBrand && !needsOnboarding;
  // Admins keep the creator app as home but can also open the brand portal of brands they belong to (preview).
  const brandView = isBrand || account.role === 'admin';
  const onBrandPage = /^\/brand(-campaign|-clips)?(\/|$)/.test(path);
  return (
    <SideMenuProvider>
    <View style={{ flex: 1, flexDirection: 'row' }}>
    {creator && isWide && !(brandView && onBrandPage) ? <DesktopSidebar /> : null}
    {brandView && isWide && (isBrand || onBrandPage) ? <BrandSidebar /> : null}
    <View style={{ flex: 1 }}>
    <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: color.canvas } }}>
      <Stack.Protected guard={brandView}>
        <Stack.Screen name="brand" />
        <Stack.Screen name="brand-campaign/[id]" />
        <Stack.Screen name="brand-clips/[id]" />
      </Stack.Protected>
      <Stack.Protected guard={needsOnboarding}>
        <Stack.Screen name="onboarding" options={{ gestureEnabled: false }} />
      </Stack.Protected>
      <Stack.Protected guard={creator}>
        <Stack.Screen name="dashboard" />
        <Stack.Screen name="campaign/[id]" />
        <Stack.Screen name="workspace/[id]" />
        <Stack.Screen name="performance" />
        <Stack.Screen name="notifications" />
        <Stack.Screen name="payouts" />
        <Stack.Screen name="help" />
        <Stack.Screen name="referral" />
        <Stack.Screen name="rank" />
        <Stack.Screen name="recap" />
        <Stack.Screen name="trim" />
        <Stack.Screen name="dispute" options={{ presentation: 'modal' }} />
        <Stack.Screen name="submit/[campaignId]" options={{ presentation: 'modal' }} />
        <Stack.Screen name="take/[id]" />
        <Stack.Screen name="profile/edit" />
        <Stack.Screen name="profile/socials" />
        <Stack.Screen name="profile/payout" />
      </Stack.Protected>
    </Stack>
    </View>
    </View>
    </SideMenuProvider>
  );
}
