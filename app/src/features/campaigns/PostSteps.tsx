import Feather from '@expo/vector-icons/Feather';
import * as Clipboard from 'expo-clipboard';
import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { Linking, Pressable, StyleSheet, Text, View } from 'react-native';
import { errorMessage } from '@/lib/errors';
import { logEvent } from '@/lib/analytics';
import { card, color, radius, space, type } from '@/theme/tokens';
import { assetLink, fetchAssets, type Asset, type CampaignDetail } from './api';

// Hashtags and mentions the brief asks for, pulled from the rules, the do-list and the UGC caption rules.
export function captionTags(c: CampaignDetail): string {
  const text = [...c.rules.map((r) => r.body), ...c.guidelines_do, c.ugc_brief?.caption_rules ?? ''].join(' ');
  const seen = new Set<string>();
  for (const m of text.matchAll(/(^|[\s(])([#@][A-Za-z0-9_.]{2,30})/g)) seen.add(m[2]!.replace(/\.$/, ''));
  return [...seen].sort((a, b) => (a[0] === b[0] ? 0 : a[0] === '#' ? -1 : 1)).join(' ');
}

// "Belum posting?" — the four steps from joining to a clip TAPP can count, with the two actions creators get stuck on:
// downloading the source and copying the required caption tags.
export function PostSteps({ c, where }: { c: CampaignDetail; where: 'take' | 'joined' }) {
  const [assets, setAssets] = useState<Asset[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const tags = captionTags(c);

  useEffect(() => {
    fetchAssets(c.id).then(setAssets, () => setAssets([]));
    logEvent('post_steps_viewed', { campaign_id: c.id, where });
  }, [c.id, where]);

  async function download() {
    setErr(null);
    const list = assets ?? [];
    if (list.length !== 1) return router.push({ pathname: '/workspace/[id]', params: { id: c.id } });
    setBusy(true);
    try {
      const url = await assetLink(list[0]!);
      if (!url) setErr('File tidak tersedia.');
      else { logEvent('source_downloaded', { campaign_id: c.id, where }); await Linking.openURL(url); }
    } catch (e) { setErr(errorMessage(e)); } finally { setBusy(false); }
  }
  async function copy() {
    try { await Clipboard.setStringAsync(tags); setCopied(true); setTimeout(() => setCopied(false), 1800); logEvent('caption_copied', { campaign_id: c.id, where }); }
    catch { /* clipboard off */ }
  }

  const steps: { title: string; body: string; action?: { label: string; icon: 'download' | 'copy' | 'check'; onPress: () => void; busy?: boolean } }[] = [
    { title: 'Unduh konten sumber', body: assets && assets.length > 1 ? `${assets.length} file tersedia di workspace.` : 'Video resmi yang boleh kamu potong jadi klip.',
      action: assets && assets.length ? { label: assets.length === 1 ? 'Unduh' : 'Buka', icon: 'download', onPress: download, busy } : undefined },
    { title: 'Edit jadi klip vertikal', body: 'Format 9:16, hook kuat di 3 detik pertama, sesuai brief.' },
    { title: 'Posting dari akunmu', body: tags ? `Wajib ada di caption: ${tags}` : 'Posting dari akun yang sudah terverifikasi di TAPP.',
      action: tags ? { label: copied ? 'Tersalin' : 'Salin', icon: copied ? 'check' : 'copy', onPress: copy } : undefined },
    { title: 'Tempel link videonya di sini', body: 'Views mulai dihitung setelah klip disubmit.' },
  ];

  return (
    <View style={styles.card}>
      <Text style={styles.head}>Belum posting? Ini langkahnya</Text>
      {steps.map((s, i) => (
        <View key={s.title} style={styles.row}>
          <Text style={styles.num}>{i + 1}</Text>
          <View style={{ flex: 1, gap: 2 }}>
            <Text style={styles.title}>{s.title}</Text>
            <Text style={styles.body}>{s.body}</Text>
          </View>
          {s.action ? (
            <Pressable onPress={s.action.onPress} disabled={s.action.busy} accessibilityRole="button"
              style={({ pressed }) => [styles.btn, pressed && { opacity: 0.75 }]}>
              <Feather name={s.action.icon} size={14} color={color.link} />
              <Text style={styles.btnText}>{s.action.busy ? '…' : s.action.label}</Text>
            </Pressable>
          ) : null}
        </View>
      ))}
      {err ? <Text style={styles.err}>{err}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  card: { alignSelf: 'stretch', ...card, borderRadius: radius.lg, padding: space.lg, gap: space.md },
  head: { ...type.label, color: color.text },
  row: { flexDirection: 'row', gap: space.md, alignItems: 'center' },
  num: { ...type.label, fontSize: 12, color: color.link, width: 22, height: 22, borderRadius: 11, textAlign: 'center', lineHeight: 22, backgroundColor: color.accentSoft },
  title: { ...type.label, color: color.text },
  body: { ...type.caption, color: color.textMuted },
  btn: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingHorizontal: space.md, height: 34, borderRadius: radius.pill, borderWidth: 1, borderColor: color.borderStrong },
  btnText: { ...type.caption, color: color.link, fontFamily: type.label.fontFamily },
  err: { ...type.caption, color: color.danger },
});
