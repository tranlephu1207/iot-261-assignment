import { Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import {
  isSimulatedSample,
  Metric,
  newestSampleTs,
  NodeKey,
  nodes,
  Session,
  Snapshot,
  verdict,
} from '../../../coreiot';
import { AnomalyCard, Detector } from '../../components/AnomalyCard';
import { Banner } from '../../components/Banner';
import { FanQuickCard, FanStatus } from '../../components/FanQuickCard';
import { Landscape } from '../../components/Landscape';
import { NodeSwitch } from '../../components/NodeSwitch';
import { SectionHeading } from '../../components/SectionHeading';
import {
  blueGradientBg,
  cardShadow,
  formatNumber,
  formatTime,
  metrics,
  palette,
  STALE_AFTER_MS,
  TabKey,
} from '../../theme/tokens';

const OVERHEAT_ALARM = 'ROOM_OVERHEAT';

type Props = {
  session: Session;
  data: Snapshot;
  node: NodeKey;
  metric: Metric;
  fanStatus: FanStatus;
  onSelectNode: (node: NodeKey) => void;
  onSelectMetric: (metric: Metric) => void;
  onNavigate: (tab: TabKey) => void;
  onControlFan: (on: boolean) => void;
};

export function OverviewTab({
  session,
  data,
  node,
  metric,
  fanStatus,
  onSelectNode,
  onSelectMetric,
  onNavigate,
  onControlFan,
}: Props) {
  const info = nodes.find((n) => n.key === node)!;
  const env = data.env[node];
  const hasNode = !!session.nodeIds[node];
  const latest = newestSampleTs(env);
  const envFresh = latest > 0 && fanStatus.now - latest <= STALE_AFTER_MS;
  const alarm = data.alarms[node];
  const simulatedMetrics = metrics.filter((m) => isSimulatedSample(env, m.key));
  const statusColor = envFresh ? '#4ADE80' : latest ? '#FBBF24' : '#CBD5E1';
  const statusLabel = envFresh ? 'Live' : latest ? 'Waiting for a new sample' : 'Not connected';
  const alarmText =
    alarm?.type === OVERHEAT_ALARM
      ? `Overheat alarm on ${info.label} since ${formatTime(alarm.createdTime)}.`
      : `Alarm ${alarm?.type} is active on ${info.label}.`;

  const detectors: Detector[] = [
    {
      key: 'gateway',
      title: 'Gateway detector',
      model: 'One-Class SVM',
      icon: 'server',
      verdict: verdict(data.ai, info.aiPrefix + '_anomaly'),
      score: data.ai[info.aiPrefix + '_score']?.[0]?.value,
    },
    ...(env.tinyml_anomaly
      ? [
          {
            key: 'device',
            title: 'On-device TinyML',
            model: 'TensorFlow Lite Micro',
            icon: 'cpu' as const,
            verdict: verdict(env, 'tinyml_anomaly'),
            score: env.tinyml_score?.[0]?.value,
          },
        ]
      : []),
  ];

  return (
    <>
      <View style={s.hero}>
        <Landscape />
        <View style={s.heroContent}>
          <View style={s.between}>
            <View style={s.statusPill}>
              <View style={[s.statusDot, { backgroundColor: statusColor }]} />
              <Text style={s.statusPillText}>{statusLabel}</Text>
            </View>
          </View>
          <View style={{ gap: 2 }}>
            <Text style={s.heroTitle}>Bedroom · {info.label}</Text>
            <Text style={s.heroSub}>
              {latest ? 'Last sample at ' + formatTime(latest) : 'No readings from this node yet'}
            </Text>
          </View>
        </View>
      </View>

      <NodeSwitch node={node} nodeIds={session.nodeIds} onChange={onSelectNode} />

      {!!alarm && <Banner tone="danger" icon="alert-octagon" text={alarmText} />}
      {simulatedMetrics.length > 0 && (
        <Banner
          tone="warn"
          icon="alert-triangle"
          text={`${simulatedMetrics.map((m) => m.label).join(', ')}: the last sample was simulated. Waiting for the sensor.`}
        />
      )}
      {!hasNode && (
        <Banner tone="danger" icon="alert-circle" text={`${info.device} was not found.`} />
      )}

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Environment"
          right={
            hasNode ? (
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="View charts"
                onPress={() => onNavigate('charts')}
                style={({ pressed }) => [s.linkPill, pressed && { opacity: 0.72 }]}
              >
                <Text style={s.linkPillText}>View charts</Text>
                <Icon name="chevron-right" size={14} color={palette.primary} />
              </Pressable>
            ) : null
          }
        />

        <View style={s.metricsRow}>
          {metrics.map((m) => {
            const point = env[m.key]?.[0];
            const simulated = isSimulatedSample(env, m.key);
            const stale = !simulated && !!point && fanStatus.now - point.ts > STALE_AFTER_MS;
            const selected = metric === m.key;
            return (
              <Pressable
                key={m.key}
                accessibilityRole="button"
                accessibilityLabel={m.label}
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
                      Simulated
                    </Text>
                  </View>
                ) : stale ? (
                  <View style={[s.microBadge, { backgroundColor: palette.warnBg }]}>
                    <Text style={[s.microBadgeText, { color: palette.warn }]} numberOfLines={1}>
                      Old sample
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
        <SectionHeading title="Anomaly detection" />
        <AnomalyCard detectors={detectors} />
      </View>

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Quick control"
          right={
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Fan details"
              onPress={() => onNavigate('devices')}
              style={({ pressed }) => [s.linkPill, pressed && { opacity: 0.72 }]}
            >
              <Text style={s.linkPillText}>Details</Text>
              <Icon name="chevron-right" size={14} color={palette.primary} />
            </Pressable>
          }
        />
        <FanQuickCard fanId={session.fanId} {...fanStatus} onControl={onControlFan} />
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
    paddingHorizontal: 14,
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
    fontSize: 26,
    fontWeight: '800',
    color: palette.ink,
    letterSpacing: -0.6,
    fontVariant: ['tabular-nums'],
    flexShrink: 1,
  },
  metricUnit: { fontSize: 13, fontWeight: '600', color: palette.muted },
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
