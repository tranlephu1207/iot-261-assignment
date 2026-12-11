import { Pressable, StyleSheet, Text, View } from 'react-native';
import { NodeKey, nodes } from '../../coreiot';
import { cardShadow, palette } from '../theme/tokens';

interface NodeSwitchProps {
  node: NodeKey;
  nodeIds: Record<NodeKey, string | undefined>;
  onChange: (node: NodeKey) => void;
}

export function NodeSwitch({ node, nodeIds, onChange }: NodeSwitchProps) {
  return (
    <View style={s.track} accessibilityRole="tablist">
      {nodes.map((item) => {
        const active = node === item.key;
        const missing = !nodeIds[item.key];
        return (
          <Pressable
            key={item.key}
            accessibilityRole="tab"
            accessibilityLabel={item.label}
            accessibilityState={{ selected: active, disabled: missing }}
            disabled={missing}
            onPress={() => onChange(item.key)}
            style={({ pressed }) => [s.item, active && s.itemActive, pressed && s.itemPressed]}
          >
            <Text style={[s.label, active && s.labelActive, missing && s.labelMissing]}>
              {item.label}
            </Text>
            <Text style={[s.device, missing && s.labelMissing]} numberOfLines={1}>
              {missing ? 'Not found' : item.device}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const s = StyleSheet.create({
  track: {
    flexDirection: 'row',
    backgroundColor: palette.surfaceMuted,
    padding: 4,
    borderRadius: 16,
    gap: 4,
  },
  item: {
    flex: 1,
    minHeight: 48,
    paddingVertical: 7,
    paddingHorizontal: 8,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 1,
  },
  itemActive: { backgroundColor: palette.surface, ...cardShadow },
  itemPressed: { opacity: 0.75 },
  label: { fontSize: 14, fontWeight: '700', color: palette.sub },
  labelActive: { color: palette.primary },
  labelMissing: { color: palette.muted },
  device: { fontSize: 11, fontWeight: '500', color: palette.muted },
});
