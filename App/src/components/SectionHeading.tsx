import { ReactNode } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { blueGradientBg, palette } from '../theme/tokens';

export function SectionHeading({ title, right }: { title: string; right?: ReactNode }) {
  return (
    <View style={s.between}>
      <View style={s.left}>
        <View style={s.accent} />
        <Text style={s.title}>{title}</Text>
      </View>
      {right}
    </View>
  );
}

const s = StyleSheet.create({
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  left: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  accent: {
    width: 4,
    height: 18,
    borderRadius: 99,
    backgroundColor: palette.primary,
    backgroundImage: blueGradientBg,
  },
  title: { fontSize: 17, fontWeight: '800', color: palette.titleBlue, letterSpacing: -0.3 },
});
