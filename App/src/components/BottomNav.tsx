import { ComponentProps } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { blueGradientBg, navShadow, palette, TabKey } from '../theme/tokens';

const tabs: { key: TabKey; label: string; icon: ComponentProps<typeof Icon>['name'] }[] = [
  { key: 'overview', label: 'Overview', icon: 'grid' },
  { key: 'charts', label: 'Charts', icon: 'trending-up' },
  { key: 'devices', label: 'Devices', icon: 'sliders' },
];

export function BottomNav({ tab, onChange }: { tab: TabKey; onChange: (next: TabKey) => void }) {
  return (
    <View style={s.wrap}>
      <View style={s.bar}>
        {tabs.map((item) => {
          const active = tab === item.key;
          return (
            <Pressable
              key={item.key}
              accessibilityRole="tab"
              accessibilityLabel={item.label}
              accessibilityState={{ selected: active }}
              onPress={() => onChange(item.key)}
              style={({ pressed }) => [s.item, pressed && { opacity: 0.8 }]}
            >
              <View style={[s.pill, active && s.pillActive]}>
                <Icon name={item.icon} size={19} color={active ? '#FFFFFF' : palette.muted} />
              </View>
              <Text style={[s.label, active && s.labelActive]}>{item.label}</Text>
            </Pressable>
          );
        })}
      </View>
    </View>
  );
}

const s = StyleSheet.create({
  wrap: {
    paddingHorizontal: 16,
    paddingTop: 6,
    paddingBottom: 10,
    backgroundColor: palette.bg,
  },
  bar: {
    flexDirection: 'row',
    backgroundColor: palette.surface,
    borderRadius: 22,
    paddingVertical: 8,
    paddingHorizontal: 8,
    borderWidth: 1,
    borderColor: palette.border,
    ...navShadow,
  },
  item: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 4,
    paddingVertical: 2,
  },
  pill: {
    width: 48,
    height: 32,
    borderRadius: 16,
    alignItems: 'center',
    justifyContent: 'center',
  },
  pillActive: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  label: { fontSize: 11.5, fontWeight: '600', color: palette.muted },
  labelActive: { color: palette.titleBlue, fontWeight: '800' },
});
