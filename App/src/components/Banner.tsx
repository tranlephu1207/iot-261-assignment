import { ComponentProps } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { palette } from '../theme/tokens';

export function Banner({
  tone = 'danger',
  icon,
  text,
}: {
  tone?: 'danger' | 'warn' | 'success';
  icon: ComponentProps<typeof Icon>['name'];
  text: string;
}) {
  const colors =
    tone === 'success'
      ? { bg: palette.successBg, border: palette.successBorder, fg: palette.success }
      : tone === 'warn'
        ? { bg: palette.warnBg, border: palette.warnBorder, fg: palette.warn }
        : { bg: palette.dangerBg, border: palette.dangerBorder, fg: palette.danger };
  return (
    <View style={[s.banner, { backgroundColor: colors.bg, borderColor: colors.border }]}>
      <Icon name={icon} size={16} color={colors.fg} style={{ marginTop: 2 }} />
      <Text accessibilityRole="alert" style={[s.text, { color: colors.fg }]}>
        {text}
      </Text>
    </View>
  );
}

const s = StyleSheet.create({
  banner: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 9,
    paddingHorizontal: 12,
    paddingVertical: 10,
    borderRadius: 14,
    borderWidth: 1,
  },
  text: { flex: 1, fontSize: 13.5, lineHeight: 19, fontWeight: '500' },
});
