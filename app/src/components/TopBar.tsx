import Feather from '@expo/vector-icons/Feather';
import { router, useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { unreadCount } from '@/features/notifications/api';
import { useAuth } from '@/providers/AuthProvider';
import { color, radius, space, type } from '@/theme/tokens';
import { MenuButton } from './SideMenu';

// Tab screen header (konten-style): menu, title, "Ajak & cuan" pill (Founding Clippers only), bell with unread dot.
// Desktop has the sidebar on every page (SideMenu DesktopSidebar), phones the hamburger. `back` is kept for callers.
export function TopBar({ title }: { title: string; back?: boolean }) {
  const [unread, setUnread] = useState(0);
  const founding = useAuth().account?.founding ?? false;
  useFocusEffect(useCallback(() => { unreadCount().then(setUnread).catch(() => {}); }, []));
  return (
    <View style={styles.top}>
      <MenuButton />
      <Text style={styles.title} accessibilityRole="header" numberOfLines={1}>{title}</Text>
      {founding ? (
        <Pressable onPress={() => router.push('/referral')} accessibilityRole="button" style={({ pressed }) => [styles.invite, pressed && { opacity: 0.8 }]}>
          <Feather name="gift" size={14} color="#F5C451" />
          <Text style={styles.inviteText}>AJAK & CUAN</Text>
        </Pressable>
      ) : null}
      <Pressable onPress={() => router.push('/notifications')} hitSlop={8} accessibilityRole="button"
        accessibilityLabel={unread ? `Notifikasi, ${unread} belum dibaca` : 'Notifikasi'} style={styles.iconBtn}>
        <Feather name="bell" size={19} color={color.text} />
        {unread ? <View style={styles.dot} /> : null}
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  top: { flexDirection: 'row', alignItems: 'center', gap: space.sm },
  title: { ...type.heading, fontSize: 22, lineHeight: 28, color: color.text, flex: 1 },
  invite: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: 12, height: 34, borderRadius: radius.pill,
    borderWidth: 1, borderColor: 'rgba(245,196,81,0.45)', backgroundColor: 'rgba(245,196,81,0.10)' },
  inviteText: { ...type.label, fontSize: 12, letterSpacing: 0.6, color: '#F5C451' },
  iconBtn: { width: 40, height: 40, borderRadius: 20, alignItems: 'center', justifyContent: 'center', backgroundColor: color.surfaceRaised },
  dot: { position: 'absolute', top: 9, right: 10, width: 8, height: 8, borderRadius: 4, backgroundColor: color.blueLight },
});
