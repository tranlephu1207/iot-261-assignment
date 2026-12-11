import { Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { isSimulatedSample, Metric, Series } from '../../../coreiot';
import { Banner } from '../../components/Banner';
import { FanFeedback, FanQuickCard } from '../../components/FanQuickCard';
import { Landscape } from '../../components/Landscape';
import { SectionHeading } from '../../components/SectionHeading';
import {
  blueGradientBg,
  cardShadow,
  formatNumber,
  formatTime,
  getAirQualityBadge,
  metrics,
  palette,
  TabKey,
} from '../../theme/tokens';

export function OverviewTab({
  env,
  envId,
  fanId,
  fan,
  fanOn,
  fanOff,
  fanSimulated,
  latest,
  envFresh,
  now,
  metric,
  sending,
  feedback,
  onSelectMetric,
  onNavigate,
  onControlFan,
}: {
  env: Series;
  envId?: string;
  fanId?: string;
  fan?: { ts: number; value: string | number | boolean };
  fanOn: boolean;
  fanOff: boolean;
  fanSimulated: boolean;
  latest: number;
  envFresh: boolean;
  now: number;
  metric: Metric;
  sending: boolean;
  feedback: FanFeedback;
  onSelectMetric: (m: Metric) => void;
  onNavigate: (tab: TabKey) => void;
  onControlFan: (on: boolean) => void;
}) {
  const simulatedMetrics = metrics.filter((m) => isSimulatedSample(env, m.key));
  const pm25Value = isSimulatedSample(env, 'pm25') ? undefined : env.pm25?.[0]?.value;
  const aqi = getAirQualityBadge(pm25Value);

  return (
    <>
      <View style={s.hero}>
        <Landscape />
        <View style={s.heroContent}>
          <View style={s.between}>
            <View style={s.statusPill}>
              <View
                style={[
                  s.statusDot,
                  { backgroundColor: envFresh ? '#4ADE80' : latest ? '#FBBF24' : '#CBD5E1' },
                ]}
              />
              <Text style={s.statusPillText}>
                {envFresh ? 'Đang cập nhật' : latest ? 'Chờ mẫu mới' : 'Chờ kết nối'}
              </Text>
            </View>
            {aqi && (
              <View style={[s.aqiPill, { backgroundColor: aqi.bg }]}>
                <Text style={[s.aqiText, { color: aqi.color }]}>{aqi.label}</Text>
              </View>
            )}
          </View>
          <View style={{ gap: 2 }}>
            <Text style={s.heroTitle}>Phòng học</Text>
            <Text style={s.heroSub}>
              {latest ? 'Mẫu gần nhất lúc ' + formatTime(latest) : 'Chưa nhận được số đo từ cảm biến'}
            </Text>
          </View>
        </View>
      </View>

      {simulatedMetrics.length > 0 && (
        <Banner
          tone="warn"
          icon="alert-triangle"
          text={`${simulatedMetrics.map((m) => m.label).join(', ')} đang lưu mẫu mô phỏng. Chờ cảm biến gửi số đo mới.`}
        />
      )}
      {!envId && (
        <Banner tone="danger" icon="alert-circle" text="Chưa tìm thấy thiết bị Room-Environment." />
      )}

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Môi trường"
          right={
            envId ? (
              <Pressable
                onPress={() => onNavigate('charts')}
                style={({ pressed }) => [s.linkPill, pressed && { opacity: 0.72 }]}
              >
                <Text style={s.linkPillText}>Xem biểu đồ</Text>
                <Icon name="chevron-right" size={14} color={palette.primary} />
              </Pressable>
            ) : null
          }
        />

        <View style={s.metricsRow}>
          {metrics.map((m) => {
            const point = env[m.key]?.[0];
            const simulated = isSimulatedSample(env, m.key);
            const stale = !simulated && !!point && now - point.ts > 60000;
            const selected = metric === m.key;
            return (
              <Pressable
                key={m.key}
                onPress={() => onSelectMetric(m.key)}
                style={({ pressed }) => [
                  s.metricCard,
                  selected && { borderColor: palette.primary },
                  pressed && { opacity: 0.88 },
                ]}
              >
                <View style={s.between}>
                  <View style={[s.metricIconWrap, { backgroundColor: m.tint }]}>
                    <Icon name={m.icon} color={m.color} size={17} />
                  </View>
                  {selected && <View style={s.selectedDot} />}
                </View>

                <Text style={s.metricLabel} numberOfLines={1}>
                  {m.label}
                </Text>

                <View style={s.valueRow}>
                  <Text style={s.metricNumber} adjustsFontSizeToFit numberOfLines={1}>
                    {formatNumber(simulated ? undefined : point?.value)}
                  </Text>
                  <Text style={s.metricUnit}>{m.unit}</Text>
                </View>

                {simulated ? (
                  <View style={[s.microBadge, { backgroundColor: palette.dangerBg }]}>
                    <Text style={[s.microBadgeText, { color: palette.danger }]} numberOfLines={1}>
                      Mô phỏng
                    </Text>
                  </View>
                ) : stale ? (
                  <View style={[s.microBadge, { backgroundColor: palette.warnBg }]}>
                    <Text style={[s.microBadgeText, { color: palette.warn }]} numberOfLines={1}>
                      Mẫu cũ
                    </Text>
                  </View>
                ) : (
                  <Text style={s.metricTime} numberOfLines={1}>
                    {point ? formatTime(point.ts) : '—'}
                  </Text>
                )}

                {selected && <View style={s.selectedBar} />}
              </Pressable>
            );
          })}
        </View>
      </View>

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Điều khiển nhanh"
          right={
            <Pressable
              onPress={() => onNavigate('devices')}
              style={({ pressed }) => [s.linkPill, pressed && { opacity: 0.72 }]}
            >
              <Text style={s.linkPillText}>Chi tiết</Text>
              <Icon name="chevron-right" size={14} color={palette.primary} />
            </Pressable>
          }
        />
        <FanQuickCard
          fanId={fanId}
          fan={fan}
          fanOn={fanOn}
          fanOff={fanOff}
          fanSimulated={fanSimulated}
          now={now}
          sending={sending}
          feedback={feedback}
          onControl={onControlFan}
        />
      </View>
    </>
  );
}

const s = StyleSheet.create({
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  hero: {
    overflow: 'hidden',
    borderRadius: 24,
    height: 152,
    backgroundColor: palette.primaryDark,
  },
  heroContent: {
    position: 'absolute',
    top: 0,
    right: 0,
    bottom: 0,
    left: 0,
    padding: 18,
    justifyContent: 'space-between',
  },
  statusPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: palette.primaryDeep,
    paddingHorizontal: 11,
    paddingVertical: 5,
    borderRadius: 999,
  },
  statusDot: { width: 7, height: 7, borderRadius: 99 },
  statusPillText: { fontSize: 12, fontWeight: '700', color: '#FFFFFF' },
  aqiPill: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999 },
  aqiText: { fontSize: 12, fontWeight: '700' },
  heroTitle: { fontSize: 25, fontWeight: '800', color: '#FFFFFF', letterSpacing: -0.6 },
  heroSub: { fontSize: 13.5, color: '#D7ECFF', fontWeight: '500' },
  linkPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 2,
    backgroundColor: palette.primarySoft,
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 999,
  },
  linkPillText: { fontSize: 12, fontWeight: '700', color: palette.primary },
  metricsRow: { flexDirection: 'row', gap: 10 },
  metricCard: {
    flex: 1,
    minWidth: 0,
    backgroundColor: palette.surface,
    borderRadius: 20,
    paddingHorizontal: 11,
    paddingTop: 12,
    paddingBottom: 14,
    gap: 6,
    borderWidth: 1.5,
    borderColor: palette.border,
    overflow: 'hidden',
    ...cardShadow,
  },
  metricIconWrap: {
    width: 34,
    height: 34,
    borderRadius: 11,
    alignItems: 'center',
    justifyContent: 'center',
  },
  selectedDot: { width: 7, height: 7, borderRadius: 99, backgroundColor: palette.primary },
  metricLabel: { fontSize: 12.5, fontWeight: '600', color: palette.sub, marginTop: 2 },
  valueRow: { flexDirection: 'row', alignItems: 'baseline', gap: 3 },
  metricNumber: {
    fontSize: 21,
    fontWeight: '800',
    color: palette.ink,
    letterSpacing: -0.6,
    fontVariant: ['tabular-nums'],
    flexShrink: 1,
  },
  metricUnit: { fontSize: 11.5, fontWeight: '600', color: palette.muted },
  metricTime: { fontSize: 11, color: palette.muted, fontVariant: ['tabular-nums'] },
  microBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 6,
  },
  microBadgeText: { fontSize: 10.5, fontWeight: '700' },
  selectedBar: {
    position: 'absolute',
    left: 16,
    right: 16,
    bottom: 0,
    height: 3.5,
    borderTopLeftRadius: 4,
    borderTopRightRadius: 4,
    backgroundColor: palette.primary,
    backgroundImage: blueGradientBg,
  },
});
