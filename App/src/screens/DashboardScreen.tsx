import { useCallback, useEffect, useState } from 'react';
import { AppState, Pressable, RefreshControl, ScrollView, StyleSheet, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { isSimulatedSample, Metric, Series, Session, SessionExpired } from '../../coreiot';
import { Banner } from '../components/Banner';
import { BottomNav } from '../components/BottomNav';
import { Brand } from '../components/Brand';
import { FanFeedback } from '../components/FanQuickCard';
import { errorMessage, metrics, palette, TabKey } from '../theme/tokens';
import { ChartsTab } from './tabs/ChartsTab';
import { DevicesTab } from './tabs/DevicesTab';
import { OverviewTab } from './tabs/OverviewTab';

export function DashboardScreen({
  session,
  logout,
}: {
  session: Session;
  logout: (reason?: string) => void;
}) {
  const [tab, setTab] = useState<TabKey>('overview');
  const [data, setData] = useState<{ env: Series; motor: Series }>({ env: {}, motor: {} });
  const [metric, setMetric] = useState<Metric>('temperature');
  const [hours, setHours] = useState(1);
  const [error, setError] = useState('');
  const [feedback, setFeedback] = useState<FanFeedback>(null);
  const [sending, setSending] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const [now, setNow] = useState(Date.now);
  const expire = useCallback(() => logout('Phiên đã hết hạn. Vui lòng đăng nhập lại.'), [logout]);

  useEffect(() => {
    let active = true;
    let loading = false;
    async function load() {
      if (loading || AppState.currentState === 'background') return;
      loading = true;
      setNow(Date.now());
      try {
        const result = await session.latest();
        if (active) {
          setData(result);
          setError('');
        }
      } catch (e) {
        if (!active) return;
        if (e instanceof SessionExpired) expire();
        else setError(errorMessage(e));
      } finally {
        loading = false;
        if (active) setRefreshing(false);
      }
    }
    void load();
    const timer = setInterval(load, 5000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [session, refresh, expire]);

  function triggerRefresh() {
    setRefreshing(true);
    setRefresh((n) => n + 1);
  }

  async function controlFan(on: boolean) {
    if (sending) return;
    setSending(true);
    setFeedback(null);
    try {
      await session.setFan(on);
      setFeedback({
        tone: 'success',
        text: 'Gateway đã xác nhận lệnh ' + (on ? 'bật' : 'tắt') + ' quạt.',
      });
    } catch (e) {
      if (e instanceof SessionExpired) expire();
      else setFeedback({ tone: 'danger', text: errorMessage(e) });
    } finally {
      setSending(false);
      setRefresh((n) => n + 1);
    }
  }

  const { env, motor } = data;
  const latest = Math.max(...metrics.map((m) => env[m.key]?.[0]?.ts ?? 0));
  const envFresh = latest > 0 && now - latest <= 60000;
  const fan = motor.fan_on?.[0];
  const fanSimulated = isSimulatedSample(motor, 'fan_on');
  const fanState = fanSimulated ? '' : String(fan?.value);
  const fanOn = fanState === 'true';
  const fanOff = fanState === 'false';

  return (
    <View style={s.flex}>
      <View style={s.topBar}>
        <Brand subtitle="CoreIOT Monitor" />
        <View style={s.actions}>
          <Pressable
            onPress={triggerRefresh}
            accessibilityLabel="Cập nhật số đo"
            style={({ pressed }) => [s.iconBtn, pressed && { opacity: 0.7 }]}
          >
            <Icon name="refresh-cw" color={palette.primary} size={17} />
          </Pressable>
          <Pressable
            onPress={() => logout()}
            accessibilityLabel="Đăng xuất"
            style={({ pressed }) => [s.iconBtn, pressed && { opacity: 0.7 }]}
          >
            <Icon name="log-out" color={palette.sub} size={17} />
          </Pressable>
        </View>
      </View>

      <ScrollView
        style={s.flex}
        contentContainerStyle={s.screen}
        showsVerticalScrollIndicator={false}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={triggerRefresh}
            tintColor={palette.primary}
            colors={[palette.primary]}
          />
        }
      >
        {!!error && <Banner tone="danger" icon="wifi-off" text={`${error} Đang thử lại…`} />}

        {tab === 'overview' && (
          <OverviewTab
            env={env}
            envId={session.envId}
            fanId={session.fanId}
            fan={fan}
            fanOn={fanOn}
            fanOff={fanOff}
            fanSimulated={fanSimulated}
            latest={latest}
            envFresh={envFresh}
            now={now}
            metric={metric}
            sending={sending}
            feedback={feedback}
            onSelectMetric={setMetric}
            onNavigate={setTab}
            onControlFan={controlFan}
          />
        )}

        {tab === 'charts' && (
          <ChartsTab
            session={session}
            env={env}
            metric={metric}
            hours={hours}
            onSelectMetric={setMetric}
            onHoursChange={setHours}
            expire={expire}
          />
        )}

        {tab === 'devices' && (
          <DevicesTab
            session={session}
            env={env}
            envFresh={envFresh}
            fan={fan}
            fanOn={fanOn}
            fanOff={fanOff}
            fanSimulated={fanSimulated}
            now={now}
            sending={sending}
            feedback={feedback}
            onControlFan={controlFan}
            onNavigate={setTab}
            onLogout={() => logout()}
          />
        )}
      </ScrollView>

      <BottomNav tab={tab} onChange={setTab} />
    </View>
  );
}

const s = StyleSheet.create({
  flex: { flex: 1 },
  topBar: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 18,
    paddingTop: 10,
    paddingBottom: 10,
  },
  actions: { flexDirection: 'row', gap: 8, alignItems: 'center' },
  iconBtn: {
    width: 38,
    height: 38,
    borderRadius: 13,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
    alignItems: 'center',
    justifyContent: 'center',
  },
  screen: { paddingHorizontal: 18, paddingTop: 4, paddingBottom: 24, gap: 16 },
});
