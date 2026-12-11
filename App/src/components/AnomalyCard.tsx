import { ComponentProps } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { Verdict } from '../../coreiot';
import { cardShadow, palette } from '../theme/tokens';

export interface Detector {
  key: string;
  title: string;
  model: string;
  icon: ComponentProps<typeof Icon>['name'];
  verdict?: Verdict;
  score?: string | number | boolean;
}

const SCORE_DECIMALS = 3;

function formatScore(score: Detector['score']): string {
  const value = Number(score);
  return score == null || score === '' || !Number.isFinite(value)
    ? 'no score yet'
    : 'score ' + value.toFixed(SCORE_DECIMALS);
}

function chipColors(verdict?: Verdict) {
  if (verdict === 'anomaly') return { bg: palette.dangerBg, fg: palette.danger, label: 'Anomaly' };
  if (verdict === 'normal') return { bg: palette.successBg, fg: palette.success, label: 'Normal' };
  return { bg: palette.surfaceMuted, fg: palette.sub, label: 'No data' };
}

export function AnomalyCard({ detectors }: { detectors: Detector[] }) {
  return (
    <View style={s.card}>
      {detectors.map((detector, index) => {
        const chip = chipColors(detector.verdict);
        return (
          <View key={detector.key} style={[s.row, index > 0 && s.rowDivided]}>
            <View style={s.iconBadge}>
              <Icon name={detector.icon} size={16} color={palette.primary} />
            </View>
            <View style={s.text}>
              <Text style={s.title} numberOfLines={1}>
                {detector.title}
              </Text>
              <Text style={s.caption} numberOfLines={1}>
                {detector.model} · {formatScore(detector.score)}
              </Text>
            </View>
            <View style={[s.chip, { backgroundColor: chip.bg }]}>
              <View style={[s.chipDot, { backgroundColor: chip.fg }]} />
              <Text style={[s.chipText, { color: chip.fg }]}>{chip.label}</Text>
            </View>
          </View>
        );
      })}
    </View>
  );
}

const s = StyleSheet.create({
  card: {
    backgroundColor: palette.surface,
    borderRadius: 20,
    paddingHorizontal: 14,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  row: { flexDirection: 'row', alignItems: 'center', gap: 11, paddingVertical: 13 },
  rowDivided: { borderTopWidth: 1, borderTopColor: '#EAF1FA' },
  iconBadge: {
    width: 34,
    height: 34,
    borderRadius: 11,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.primarySoft,
  },
  text: { flex: 1, minWidth: 0, gap: 1 },
  title: { fontSize: 14.5, fontWeight: '700', color: palette.ink },
  caption: { fontSize: 12, color: palette.muted, fontVariant: ['tabular-nums'] },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 999,
  },
  chipDot: { width: 7, height: 7, borderRadius: 99 },
  chipText: { fontSize: 12, fontWeight: '700' },
});
