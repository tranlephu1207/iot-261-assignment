import { useEffect, useId, useState } from 'react';
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import Svg, { Circle, Defs, Line, LinearGradient, Path, Polyline, Stop } from 'react-native-svg';
import { Metric, Session, SessionExpired } from '../../coreiot';
import {
  cardShadow,
  errorMessage,
  formatNumber,
  formatTime,
  metrics,
  palette,
} from '../theme/tokens';
import { Banner } from './Banner';

export function HistoryChart({
  session,
  metric,
  hours,
  onHoursChange,
  expire,
}: {
  session: Session;
  metric: Metric;
  hours: number;
  onHoursChange: (h: number) => void;
  expire: () => void;
}) {
  const [points, setPoints] = useState<Awaited<ReturnType<Session['history']>>>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [endTime, setEndTime] = useState(Date.now);
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const info = metrics.find((m) => m.key === metric)!;

  useEffect(() => {
    let active = true;
    async function fetchData() {
      try {
        const data = await session.history(metric, hours);
        if (active) {
          setPoints(data);
          setEndTime(Date.now());
          setError('');
        }
      } catch (e) {
        if (!active) return;
        if (e instanceof SessionExpired) expire();
        else setError(errorMessage(e));
      } finally {
        if (active) setLoading(false);
      }
    }
    void fetchData();
    const timer = setInterval(fetchData, 60000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [session, metric, hours, expire]);

  const values = points.map((p) => Number(p.value));
  const low = values.length ? Math.min(...values) : 0;
  const high = values.length ? Math.max(...values) : 0;
  const last = points.at(-1);
  const start = endTime - hours * 3600000;
  const chart = points.map((p, i) => ({
    x: Math.min(296, Math.max(4, 4 + ((p.ts - start) / (hours * 3600000)) * 292)),
    y: high === low ? 58 : 106 - ((values[i] - low) / (high - low)) * 92,
  }));
  const areaPath =
    chart.length > 1
      ? `M ${chart[0].x} 118 L ${chart.map((p) => `${p.x} ${p.y}`).join(' L ')} L ${chart.at(-1)!.x} 118 Z`
      : '';
  const areaGradId = `hg${uid}`;

  return (
    <View style={s.card}>
      <View style={s.header}>
        <View style={s.row}>
          <View style={[s.iconBadge, { backgroundColor: info.tint }]}>
            <Icon name={info.icon} size={18} color={info.color} />
          </View>
          <View style={s.titleWrap}>
            <Text style={s.heading} numberOfLines={1}>
              Biểu đồ {info.label.toLowerCase()}
            </Text>
            <Text style={s.caption} numberOfLines={1}>
              Trung bình theo khoảng đo ({points.length} điểm)
            </Text>
          </View>
        </View>
        <View style={s.segmentTrack}>
          {[
            { h: 1, label: '1 giờ' },
            { h: 24, label: '24 giờ' },
            { h: 168, label: '7 ngày' },
          ].map(({ h, label }) => {
            const active = hours === h;
            return (
              <Pressable
                key={h}
                onPress={() => onHoursChange(h)}
                style={[s.segmentItem, active && s.segmentActive]}
              >
                <Text style={[s.segmentText, active && s.segmentTextActive]}>{label}</Text>
              </Pressable>
            );
          })}
        </View>
      </View>

      {loading ? (
        <View style={s.placeholder}>
          <ActivityIndicator color={palette.primary} />
          <Text style={s.caption}>Đang tải dữ liệu lịch sử…</Text>
        </View>
      ) : error ? (
        <Banner tone="danger" icon="alert-circle" text={error} />
      ) : !last ? (
        <View style={s.placeholder}>
          <Icon name="bar-chart-2" size={24} color={palette.muted} />
          <Text style={s.sub}>Chưa có số đo trong khoảng này.</Text>
        </View>
      ) : (
        <>
          <View style={s.statStrip}>
            <View style={s.statCell}>
              <Text style={s.statLabel}>Thấp nhất</Text>
              <Text style={s.statValue}>
                {formatNumber(low)} <Text style={s.statUnit}>{info.unit}</Text>
              </Text>
            </View>
            <View style={s.statDivider} />
            <View style={s.statCell}>
              <Text style={s.statLabel}>Gần nhất</Text>
              <Text style={[s.statValue, { color: info.color }]}>
                {formatNumber(last.value)} <Text style={s.statUnit}>{info.unit}</Text>
              </Text>
            </View>
            <View style={s.statDivider} />
            <View style={s.statCell}>
              <Text style={s.statLabel}>Cao nhất</Text>
              <Text style={s.statValue}>
                {formatNumber(high)} <Text style={s.statUnit}>{info.unit}</Text>
              </Text>
            </View>
          </View>

          <View style={s.chartBox}>
            <View style={s.chartInner}>
              <Svg width="100%" height={154} viewBox="0 0 300 124" preserveAspectRatio="none">
                <Defs>
                  <LinearGradient id={areaGradId} x1="0%" y1="0%" x2="0%" y2="100%">
                    <Stop offset="0%" stopColor={info.color} stopOpacity="0.24" />
                    <Stop offset="100%" stopColor={info.color} stopOpacity="0.01" />
                  </LinearGradient>
                </Defs>
                {[14, 60, 106].map((y) => (
                  <Line
                    key={y}
                    x1="0"
                    x2="300"
                    y1={y}
                    y2={y}
                    stroke="#DCE6F5"
                    strokeWidth="1"
                    strokeDasharray="4 4"
                  />
                ))}
                {!!areaPath && <Path d={areaPath} fill={`url(#${areaGradId})`} />}
                {chart.length > 1 && (
                  <Polyline
                    points={chart.map((p) => `${p.x},${p.y}`).join(' ')}
                    fill="none"
                    stroke={info.color}
                    strokeWidth="2.8"
                    strokeLinejoin="round"
                    strokeLinecap="round"
                  />
                )}
                <Circle cx={chart.at(-1)!.x} cy={chart.at(-1)!.y} r="7" fill={info.color} opacity="0.2" />
                <Circle
                  cx={chart.at(-1)!.x}
                  cy={chart.at(-1)!.y}
                  r="3.8"
                  fill={info.color}
                  stroke="#FFFFFF"
                  strokeWidth="1.6"
                />
              </Svg>
            </View>
            <View style={s.between}>
              <Text style={s.caption}>{hours === 168 ? '7 ngày' : hours + ' giờ'} trước</Text>
              <Text style={s.caption}>Cập nhật {formatTime(last.ts)}</Text>
            </View>
          </View>
        </>
      )}
    </View>
  );
}

const s = StyleSheet.create({
  card: {
    backgroundColor: palette.surface,
    padding: 16,
    gap: 14,
    borderRadius: 22,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  header: { gap: 12 },
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  titleWrap: { flex: 1, minWidth: 0, gap: 1 },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  iconBadge: {
    width: 36,
    height: 36,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  heading: { fontSize: 16.5, fontWeight: '800', color: palette.titleBlue, letterSpacing: -0.3 },
  caption: { fontSize: 12, color: palette.muted, lineHeight: 17 },
  sub: { fontSize: 14, color: palette.sub, lineHeight: 20 },
  segmentTrack: {
    flexDirection: 'row',
    backgroundColor: palette.surfaceMuted,
    padding: 4,
    borderRadius: 14,
    gap: 4,
  },
  segmentItem: {
    flex: 1,
    paddingVertical: 8,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
  },
  segmentActive: { backgroundColor: palette.surface, ...cardShadow },
  segmentText: { fontSize: 13, fontWeight: '600', color: palette.sub },
  segmentTextActive: { color: palette.primary, fontWeight: '700' },
  statStrip: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#F5F9FF',
    borderRadius: 14,
    paddingVertical: 10,
    paddingHorizontal: 8,
    borderWidth: 1,
    borderColor: '#E2ECFA',
  },
  statCell: { flex: 1, alignItems: 'center', gap: 2 },
  statDivider: { width: 1, height: 26, backgroundColor: '#D6E4F7' },
  statLabel: { fontSize: 11.5, color: palette.muted, fontWeight: '500' },
  statValue: {
    fontSize: 15,
    fontWeight: '800',
    color: palette.ink,
    fontVariant: ['tabular-nums'],
  },
  statUnit: { fontSize: 11, fontWeight: '600', color: palette.muted },
  chartBox: { gap: 8 },
  chartInner: {
    backgroundColor: '#F9FBFF',
    borderRadius: 16,
    paddingTop: 8,
    paddingHorizontal: 4,
    borderWidth: 1,
    borderColor: '#E7EFFA',
  },
  placeholder: {
    height: 150,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    backgroundColor: '#F7FAFE',
    borderRadius: 16,
  },
});
