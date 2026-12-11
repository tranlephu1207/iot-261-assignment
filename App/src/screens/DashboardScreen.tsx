import { useCallback } from 'react';
import { Pressable, RefreshControl, ScrollView, StyleSheet, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { isSimulatedSample, Session } from '../../coreiot';
import { Banner } from '../components/Banner';
import { BottomNav } from '../components/BottomNav';
import { Brand } from '../components/Brand';
import { useDashboardView } from '../hooks/useDashboardView';
import { useFanControl } from '../hooks/useFanControl';
import { useLatestTelemetry } from '../hooks/useLatestTelemetry';
import { palette } from '../theme/tokens';
import { ChartsTab } from './tabs/ChartsTab';
import { DevicesTab } from './tabs/DevicesTab';
import { OverviewTab } from './tabs/OverviewTab';

type Props = {
  session: Session;
  logout: (reason?: string) => void;
};

export function DashboardScreen({ session, logout }: Props) {
  const expire = useCallback(
    () => logout('Your session has expired. Please sign in again.'),
    [logout],
  );
  const view = useDashboardView(session.nodeIds.node1 ? 'node1' : 'node2');
  const { data, error, refreshing, now, reload, pullToRefresh } = useLatestTelemetry(
    session,
    expire,
  );
  const { sending, feedback, controlFan } = useFanControl(session, expire, reload);

  const fan = data.motor.fan_on?.[0];
  const fanSimulated = isSimulatedSample(data.motor, 'fan_on');
  const fanState = fanSimulated ? '' : String(fan?.value);
  const fanStatus = {
    fan,
    fanOn: fanState === 'true',
    fanOff: fanState === 'false',
    fanSimulated,
    now,
    sending,
    feedback,
  };

  return (
    <View style={s.flex}>
      <View style={s.topBar}>
        <Brand subtitle="CoreIOT Monitor" />
        <View style={s.actions}>
          <Pressable
            onPress={pullToRefresh}
            accessibilityRole="button"
            accessibilityLabel="Refresh readings"
            style={({ pressed }) => [s.iconBtn, pressed && { opacity: 0.7 }]}
          >
            <Icon name="refresh-cw" color={palette.primary} size={17} />
          </Pressable>
          <Pressable
            onPress={() => logout()}
            accessibilityRole="button"
            accessibilityLabel="Sign out"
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
            onRefresh={pullToRefresh}
            tintColor={palette.primary}
            colors={[palette.primary]}
          />
        }
      >
        {!!error && <Banner tone="danger" icon="wifi-off" text={`${error} Retrying…`} />}

        {view.tab === 'overview' && (
          <OverviewTab
            session={session}
            data={data}
            node={view.node}
            metric={view.metric}
            fanStatus={fanStatus}
            onSelectNode={view.setNode}
            onSelectMetric={view.setMetric}
            onNavigate={view.setTab}
            onControlFan={controlFan}
          />
        )}

        {view.tab === 'charts' && (
          <ChartsTab
            session={session}
            env={data.env[view.node]}
            node={view.node}
            metric={view.metric}
            hours={view.hours}
            onSelectNode={view.setNode}
            onSelectMetric={view.setMetric}
            onHoursChange={view.setHours}
            expire={expire}
          />
        )}

        {view.tab === 'devices' && (
          <DevicesTab
            session={session}
            data={data}
            fanStatus={fanStatus}
            onControlFan={controlFan}
            onOpenCharts={(node) => {
              view.setNode(node);
              view.setTab('charts');
            }}
            onLogout={() => logout()}
          />
        )}
      </ScrollView>

      <BottomNav tab={view.tab} onChange={view.setTab} />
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
