import { Image, StyleSheet, Text, View } from 'react-native';
import Svg, { Circle, Defs, LinearGradient, Path, Polygon, RadialGradient, Stop, Text as SvgText, TextPath } from 'react-native-svg';

// "Founding Clipper" platinum seal (migration 0096): scalloped rim, dark core, ring lettering, TAPP mark.
const HI = '#F4F6FA', MID = '#9AA3B5', LO = '#2C313C';
const RIM = Array.from({ length: 48 }, (_, k) => {
  const a = ((k * 7.5 - 90) * Math.PI) / 180, r = k % 2 === 0 ? 30 : 28.2;
  return `${(32 + r * Math.cos(a)).toFixed(2)},${(32 + r * Math.sin(a)).toFixed(2)}`;
}).join(' ');

export function FoundingBadge({ size = 96 }: { size?: number }) {
  const lettering = size >= 48;   // ring text is unreadable at pill size
  return (
    <View style={{ width: size, height: size, alignItems: 'center', justifyContent: 'center' }} accessibilityLabel="Founding Clipper">
      <Svg width={size} height={size} viewBox="0 0 64 64" style={StyleSheet.absoluteFill}>
        <Defs>
          <LinearGradient id="fc-rim" x1="0.1" y1="0" x2="0.9" y2="1">
            <Stop offset="0" stopColor={HI} /><Stop offset="0.5" stopColor={MID} /><Stop offset="1" stopColor={LO} />
          </LinearGradient>
          <RadialGradient id="fc-core" cx="0.35" cy="0.25" r="0.85">
            <Stop offset="0" stopColor="#1A2233" /><Stop offset="1" stopColor="#05070C" />
          </RadialGradient>
          <Path id="fc-ring" d="M32 32 m-20.5 0 a20.5 20.5 0 1 1 41 0 a20.5 20.5 0 1 1 -41 0" />
        </Defs>
        <Polygon points={RIM} fill="url(#fc-rim)" />
        <Circle cx={32} cy={32} r={25.5} fill="url(#fc-core)" stroke={HI} strokeOpacity={0.6} strokeWidth={0.7} />
        {lettering ? <>
          <Circle cx={32} cy={32} r={15.2} fill="none" stroke={HI} strokeOpacity={0.35} strokeWidth={0.6} />
          <SvgText fontSize={4.4} fontWeight="600" fill={HI} fillOpacity={0.9}>
            <TextPath href="#fc-ring" startOffset="0">FOUNDING CLIPPER · TAPP · EST. 2026 ·</TextPath>
          </SvgText>
        </> : null}
      </Svg>
      <Image source={MARK} style={{ width: size * (lettering ? 16 : 26) / 64, height: size * (lettering ? 16 : 26) / 64 }} resizeMode="contain" accessibilityIgnoresInvertColors />
    </View>
  );
}

// Small pill used next to a creator's handle.
export function FoundingPill({ compact = false }: { compact?: boolean }) {
  return (
    <View style={[styles.pill, compact && { paddingRight: 2 }]}>
      <FoundingBadge size={16} />
      {compact ? null : <Text style={styles.text}>Founding Clipper</Text>}
    </View>
  );
}

const MARK = require('../../assets/tapp-mark-white.png');
const styles = StyleSheet.create({
  pill: { flexDirection: 'row', alignItems: 'center', gap: 5, alignSelf: 'flex-start', paddingVertical: 2, paddingLeft: 2, paddingRight: 9, borderRadius: 999,
    backgroundColor: 'rgba(12,14,20,0.82)', borderWidth: 1, borderColor: 'rgba(154,163,181,0.45)' },
  text: { fontSize: 11, fontWeight: '600', color: '#E4E8F0' },
});
