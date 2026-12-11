import { Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { isSimulatedSample, Metric, Series, Session } from '../../../coreiot';
import { Banner } from '../../components/Banner';
import { HistoryChart } from '../../components/HistoryChart';
import { SectionHeading } from '../../components/SectionHeading';
import {
  blueGradientBg,
  cardShadow,
  formatNumber,
  formatShortDateTime,
  metrics,
  palette,
} from '../../theme/tokens';

export function ChartsTab({
  session,
  env,
  metric,
  hours,
  onSelectMetric,
  onHoursChange,
  expire,
}: {
  session: Session;
  env: Series;
  metric: Metric;
  hours: number;
  onSelectMetric: (m: Metric) => void;
  onHoursChange: (h: number) => void;
  expire: () => void;
}) {
  const activeInfo = metrics.find((m) => m.key === metric)!;
  const activePoint = env[metric]?.[0];
  const activeSimulated = isSimulatedSample(env, metric);

  return (
    <>
      <View style={s.hero}>
        <View style={s.between}>
          <View style={{ gap: 3, flex: 1 }}>
            <Text style={s.heroTitle}>Phân tích lịch sử</Text>
            <Text style={s.heroSub}>Dữ liệu cảm biến Room-Environment</Text>
          </View>
          <View style={s.valueBox}>
            <Text style={s.valueText}>
              {formatNumber(activeSimulated ? undefined : activePoint?.value)}
              <Text style={s.unitText}> {activeInfo.unit}</Text>
            </Text>
            <Text style={s.valueLabel}>{activeInfo.label} hiện tại</Text>
          </View>
        </View>
      </View>

      <View style={s.pillsRow}>
        {metrics.map((m) => {
          const active = metric === m.key;
          return (
            <Pressable
              key={m.key}
              onPress={() => onSelectMetric(m.key)}
              style={[s.pill, active && s.pillActive]}
            >
              <Icon name={m.icon} size={15} color={active ? '#FFFFFF' : m.color} />
              <Text style={[s.pillText, active && { color: '#FFFFFF' }]}>{m.label}</Text>
            </Pressable>
          );
        })}
      </View>

      {session.envId ? (
        <HistoryChart
          key={`${metric}-${hours}`}
          session={session}
          metric={metric}
          hours={hours}
          onHoursChange={onHoursChange}
          expire={expire}
        />
      ) : (
        <Banner tone="danger" icon="alert-circle" text="Chưa tìm thấy thiết bị Room-Environment." />
      )}

      <View style={s.card}>
        <SectionHeading title="Thông số hiện tại" />
        <View style={{ gap: 10 }}>
          {metrics.map((m) => {
            const point = env[m.key]?.[0];
            const simulated = isSimulatedSample(env, m.key);
            return (
              <View key={m.key} style={s.summaryRow}>
                <View style={s.row}>
                  <View style={[s.iconBadge, { backgroundColor: m.tint }]}>
                    <Icon name={m.icon} size={16} color={m.color} />
                  </View>
                  <View>
                    <Text style={s.rowTitle}>{m.label}</Text>
                    <Text style={s.caption}>
                      {simulated
                        ? 'Mẫu mô phỏng'
                        : point
                          ? 'Đo lúc ' + formatShortDateTime(point.ts)
                          : 'Chưa có dữ liệu'}
                    </Text>
                  </View>
                </View>
                <Text style={s.rowValue}>
                  {formatNumber(simulated ? undefined : point?.value)}{' '}
                  <Text style={s.rowUnit}>{m.unit}</Text>
                </Text>
              </View>
            );
          })}
        </View>
      </View>
    </>
  );
}

const s = StyleSheet.create({
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 10 },
  hero: {
    borderRadius: 22,
    padding: 18,
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  heroTitle: { fontSize: 21, fontWeight: '800', color: '#FFFFFF', letterSpacing: -0.4 },
  heroSub: { fontSize: 13, color: '#D7ECFF', fontWeight: '500' },
  valueBox: {
    alignItems: 'flex-end',
    backgroundColor: palette.primaryDeep,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 14,
  },
  valueText: { fontSize: 18, fontWeight: '800', color: '#FFFFFF', fontVariant: ['tabular-nums'] },
  unitText: { fontSize: 12, fontWeight: '600', color: '#CBE4FF' },
  valueLabel: { fontSize: 11, color: '#CBE4FF', fontWeight: '600' },
  pillsRow: { flexDirection: 'row', gap: 8 },
  pill: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
    height: 42,
    borderRadius: 14,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
  },
  pillActive: {
    borderColor: palette.primaryDark,
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  pillText: { fontSize: 13.5, fontWeight: '700', color: palette.ink },
  card: {
    backgroundColor: palette.surface,
    padding: 16,
    gap: 14,
    borderRadius: 22,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  summaryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 9,
    paddingHorizontal: 10,
    borderRadius: 14,
    backgroundColor: '#F7FAFE',
    borderWidth: 1,
    borderColor: '#E8F0FA',
  },
  iconBadge: {
    width: 36,
    height: 36,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  rowTitle: { fontSize: 14.5, fontWeight: '700', color: palette.ink },
  caption: { fontSize: 12, color: palette.muted, lineHeight: 17 },
  rowValue: {
    fontSize: 16,
    fontWeight: '800',
    color: palette.titleBlue,
    fontVariant: ['tabular-nums'],
  },
  rowUnit: { fontSize: 11, fontWeight: '600', color: palette.muted },
});
