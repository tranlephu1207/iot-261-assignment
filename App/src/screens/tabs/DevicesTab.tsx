import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import {
  isSimulatedSample,
  newestSampleTs,
  NodeKey,
  nodes,
  Series,
  serverHost,
  Session,
  Snapshot,
} from '../../../coreiot';
import { Banner } from '../../components/Banner';
import { FanStatus } from '../../components/FanQuickCard';
import { SectionHeading } from '../../components/SectionHeading';
import {
  blueGradientBg,
  cardShadow,
  formatNumber,
  formatShortDateTime,
  formatTime,
  palette,
  STALE_AFTER_MS,
} from '../../theme/tokens';

type Props = {
  session: Session;
  data: Snapshot;
  fanStatus: FanStatus;
  onControlFan: (on: boolean) => void;
  onOpenCharts: (node: NodeKey) => void;
  onLogout: () => void;
};

type ChipTone = { bg: string; fg: string; label: string };

function reading(env: Series, key: string): string {
  return formatNumber(isSimulatedSample(env, key) ? undefined : env[key]?.[0]?.value);
}

function StatusChip({ tone }: { tone: ChipTone }) {
  return (
    <View style={[s.tileChip, { backgroundColor: tone.bg }]}>
      <View style={[s.tileDot, { backgroundColor: tone.fg }]} />
      <Text style={[s.tileChipText, { color: tone.fg }]}>{tone.label}</Text>
    </View>
  );
}

type NodeTileProps = {
  label: string;
  device: string;
  found: boolean;
  env: Series;
  now: number;
  onPress: () => void;
};

function NodeTile({ label, device, found, env, now, onPress }: NodeTileProps) {
  const latest = newestSampleTs(env);
  const fresh = latest > 0 && now - latest <= STALE_AFTER_MS;
  const tone: ChipTone = !found
    ? { bg: palette.dangerBg, fg: palette.danger, label: 'Missing' }
    : fresh
      ? { bg: palette.successBg, fg: palette.success, label: 'Live' }
      : { bg: palette.warnBg, fg: palette.warn, label: 'Stale' };

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${label} charts`}
      disabled={!found}
      onPress={onPress}
      style={({ pressed }) => [s.tile, pressed && { opacity: 0.86 }]}
    >
      <View style={s.between}>
        <View style={[s.tileIconBox, s.tileIconGradient]}>
          <Icon name="cpu" size={19} color="#FFFFFF" />
        </View>
        <StatusChip tone={tone} />
      </View>

      <View style={{ gap: 2 }}>
        <Text style={s.tileTitle}>{label}</Text>
        <Text style={s.tileSub} numberOfLines={1}>
          {device}
        </Text>
      </View>

      <View style={s.tileDivider} />

      <View style={s.between}>
        <Text style={s.tileMeta} numberOfLines={1}>
          {reading(env, 'temperature')}°C • {reading(env, 'humidity')}%
        </Text>
        <Icon name="chevron-right" size={15} color={palette.primary} />
      </View>
    </Pressable>
  );
}

export function DevicesTab({
  session,
  data,
  fanStatus,
  onControlFan,
  onOpenCharts,
  onLogout,
}: Props) {
  const { fan, fanOn, fanOff, fanSimulated, now, sending, feedback } = fanStatus;
  const hasFan = !!session.fanId;
  const controlDisabled = sending || !hasFan;
  const foundCount = nodes.filter((n) => session.nodeIds[n.key]).length + (hasFan ? 1 : 0);
  const fanStateLabel = fanOn ? 'On' : fanOff ? 'Off' : 'Unknown';
  const fanSubtitle = !hasFan
    ? 'Room-Fan was not found'
    : fan
      ? 'Room-Fan • ' + formatShortDateTime(fan.ts)
      : 'Room-Fan • Waiting for a report';
  const dialHint = sending
    ? 'Sending the command to the gateway…'
    : !hasFan
      ? 'No fan to control'
      : fanOn
        ? 'Tap the dial to turn the fan off'
        : 'Tap the dial to turn the fan on';
  const fanTone: ChipTone = !hasFan
    ? { bg: palette.dangerBg, fg: palette.danger, label: 'Missing' }
    : fanOn
      ? { bg: palette.primarySoft, fg: palette.titleBlue, label: 'On' }
      : { bg: palette.surfaceMuted, fg: palette.sub, label: fanOff ? 'Off' : 'Unknown' };

  return (
    <>
      <View style={[s.console, fanOn ? s.consoleOn : s.consoleOff]}>
        <View style={s.between}>
          <View style={{ gap: 2 }}>
            <Text style={[s.consoleTitle, !fanOn && { color: palette.titleBlue }]}>Room fan</Text>
            <Text style={[s.consoleSub, !fanOn && { color: palette.sub }]}>{fanSubtitle}</Text>
          </View>

          <View
            style={[
              s.consoleBadge,
              { backgroundColor: fanOn ? palette.primaryDeep : palette.primarySoft },
            ]}
          >
            <View
              style={[
                s.statusDot,
                { backgroundColor: fanOn ? '#4ADE80' : fanOff ? palette.muted : '#F59E0B' },
              ]}
            />
            <Text style={[s.consoleBadgeText, !fanOn && { color: palette.titleBlue }]}>
              {fanStateLabel}
            </Text>
          </View>
        </View>

        <View style={s.dialSection}>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={fanOn ? 'Turn the room fan off' : 'Turn the room fan on'}
            disabled={controlDisabled}
            onPress={() => onControlFan(!fanOn)}
            style={({ pressed }) => [
              s.dialOuter,
              fanOn ? s.dialOuterOn : s.dialOuterOff,
              pressed && { transform: [{ scale: 0.96 }] },
              controlDisabled && { opacity: 0.72 },
            ]}
          >
            <View style={[s.dialMiddle, fanOn ? s.dialMiddleOn : s.dialMiddleOff]}>
              <View style={[s.dialCore, !fanOn && s.dialCoreOff]}>
                {sending ? (
                  <ActivityIndicator size="large" color={fanOn ? palette.primary : '#FFFFFF'} />
                ) : (
                  <Icon
                    name={fanOn ? 'wind' : 'power'}
                    size={32}
                    color={fanOn ? palette.primary : '#FFFFFF'}
                  />
                )}
              </View>
            </View>
          </Pressable>

          <Text style={[s.dialHint, !fanOn && { color: palette.sub }]}>{dialHint}</Text>
        </View>

        <View style={[s.switchTrack, !fanOn && s.switchTrackOff]}>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Fan on"
            disabled={controlDisabled}
            onPress={() => onControlFan(true)}
            style={({ pressed }) => [
              s.switchBtn,
              fanOn && s.switchBtnWhite,
              (pressed || controlDisabled) && { opacity: 0.75 },
            ]}
          >
            <Icon name="wind" size={15} color={fanOn ? palette.primary : palette.titleBlue} />
            <Text style={[s.switchText, { color: fanOn ? palette.primary : palette.titleBlue }]}>
              Turn on
            </Text>
          </Pressable>

          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Fan off"
            disabled={controlDisabled}
            onPress={() => onControlFan(false)}
            style={({ pressed }) => [
              s.switchBtn,
              fanOff && s.switchBtnDark,
              (pressed || controlDisabled) && { opacity: 0.75 },
            ]}
          >
            <Icon name="power" size={15} color={fanOn || fanOff ? '#FFFFFF' : palette.sub} />
            <Text style={[s.switchText, { color: fanOn || fanOff ? '#FFFFFF' : palette.sub }]}>
              Turn off
            </Text>
          </Pressable>
        </View>

        {fan && now - fan.ts > STALE_AFTER_MS && (
          <Banner tone="warn" icon="clock" text="This state is old. Waiting for the gateway." />
        )}
        {fanSimulated && (
          <Banner
            tone="danger"
            icon="alert-triangle"
            text="This state comes from a simulated sample."
          />
        )}
        {!!feedback && (
          <Banner
            tone={feedback.tone}
            icon={feedback.tone === 'success' ? 'check-circle' : 'alert-circle'}
            text={feedback.text}
          />
        )}

        <View style={[s.row, { gap: 6, justifyContent: 'center' }]}>
          <Icon name="info" size={12} color={fanOn ? '#CBE4FF' : palette.muted} />
          <Text style={[s.footnote, !fanOn && { color: palette.muted }]}>
            The rule chain may change the fan again
          </Text>
        </View>
      </View>

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Connected devices"
          right={
            <Text style={s.caption}>
              {foundCount}/{nodes.length + 1} devices
            </Text>
          }
        />
        <View style={s.tileGrid}>
          {nodes.map((n) => (
            <NodeTile
              key={n.key}
              label={n.label}
              device={n.device}
              found={!!session.nodeIds[n.key]}
              env={data.env[n.key]}
              now={now}
              onPress={() => onOpenCharts(n.key)}
            />
          ))}

          <View style={s.tile}>
            <View style={s.between}>
              <View style={[s.tileIconBox, fanOn ? s.tileIconGradient : s.tileIconSoft]}>
                <Icon name="wind" size={19} color={fanOn ? '#FFFFFF' : palette.primary} />
              </View>
              <StatusChip tone={fanTone} />
            </View>

            <View style={{ gap: 2 }}>
              <Text style={s.tileTitle}>Ventilation fan</Text>
              <Text style={s.tileSub} numberOfLines={1}>
                Room-Fan
              </Text>
            </View>

            <View style={s.tileDivider} />

            <Text style={s.tileMeta} numberOfLines={1}>
              {fan ? 'Reported at ' + formatTime(fan.ts) : 'Two-way RPC'}
            </Text>
          </View>
        </View>
      </View>

      <View style={s.accountCard}>
        <View style={s.avatar}>
          <Text style={s.avatarLetter}>{(session.username.trim()[0] ?? 'U').toUpperCase()}</Text>
        </View>
        <View style={{ flex: 1, gap: 2 }}>
          <Text style={s.accountName} numberOfLines={1}>
            {session.username}
          </Text>
          <View style={[s.row, { gap: 5 }]}>
            <Icon name="shield" size={12} color={palette.primary} />
            <Text style={s.caption}>CoreIOT • {serverHost}</Text>
          </View>
        </View>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Sign out of this account"
          onPress={onLogout}
          style={({ pressed }) => [s.logoutChip, pressed && { opacity: 0.72 }]}
        >
          <Icon name="log-out" size={14} color={palette.danger} />
          <Text style={s.logoutChipText}>Sign out</Text>
        </Pressable>
      </View>
    </>
  );
}

const s = StyleSheet.create({
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  caption: { fontSize: 12, color: palette.muted, lineHeight: 17 },

  console: {
    borderRadius: 28,
    padding: 20,
    gap: 18,
  },
  consoleOn: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  consoleOff: {
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  consoleTitle: { fontSize: 21, fontWeight: '800', color: '#FFFFFF', letterSpacing: -0.4 },
  consoleSub: { fontSize: 12.5, color: '#D7ECFF', fontWeight: '500' },
  consoleBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 11,
    paddingVertical: 6,
    borderRadius: 999,
  },
  statusDot: { width: 7, height: 7, borderRadius: 99 },
  consoleBadgeText: { fontSize: 12.5, fontWeight: '700', color: '#FFFFFF' },

  dialSection: { alignItems: 'center', gap: 12, paddingVertical: 4 },
  dialOuter: {
    width: 126,
    height: 126,
    borderRadius: 63,
    alignItems: 'center',
    justifyContent: 'center',
  },
  dialOuterOn: {
    borderWidth: 1.5,
    borderColor: '#56B8FF',
  },
  dialOuterOff: { backgroundColor: '#EBF3FF' },
  dialMiddle: {
    width: 100,
    height: 100,
    borderRadius: 50,
    alignItems: 'center',
    justifyContent: 'center',
  },
  dialMiddleOn: {
    borderWidth: 1.5,
    borderColor: '#8ED1FF',
  },
  dialMiddleOff: { backgroundColor: '#D6E7FF' },
  dialCore: {
    width: 74,
    height: 74,
    borderRadius: 37,
    backgroundColor: '#FFFFFF',
    alignItems: 'center',
    justifyContent: 'center',
  },
  dialCoreOff: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  dialHint: { fontSize: 13, fontWeight: '600', color: '#E2F1FF' },

  switchTrack: {
    flexDirection: 'row',
    backgroundColor: palette.primaryDeep,
    borderRadius: 16,
    padding: 4,
    gap: 6,
  },
  switchTrackOff: { backgroundColor: '#EDF3FC' },
  switchBtn: {
    flex: 1,
    height: 44,
    borderRadius: 13,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 7,
  },
  switchBtnWhite: { backgroundColor: '#FFFFFF' },
  switchBtnDark: { backgroundColor: palette.ink },
  switchText: { fontSize: 14.5, fontWeight: '700' },
  footnote: { fontSize: 11.5, color: '#CBE4FF' },

  tileGrid: { flexDirection: 'row', flexWrap: 'wrap', gap: 12 },
  tile: {
    flexGrow: 1,
    flexBasis: '45%',
    backgroundColor: palette.surface,
    borderRadius: 22,
    padding: 14,
    gap: 12,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  tileIconBox: {
    width: 40,
    height: 40,
    borderRadius: 13,
    alignItems: 'center',
    justifyContent: 'center',
  },
  tileIconGradient: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  tileIconSoft: {
    backgroundColor: palette.primarySoft,
  },
  tileChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 999,
  },
  tileDot: { width: 6, height: 6, borderRadius: 99 },
  tileChipText: { fontSize: 11, fontWeight: '700' },
  tileTitle: { fontSize: 15, fontWeight: '800', color: palette.ink, letterSpacing: -0.2 },
  tileSub: { fontSize: 12, color: palette.muted, fontWeight: '500' },
  tileDivider: { height: 1, backgroundColor: '#EAF1FA' },
  tileMeta: {
    fontSize: 12,
    fontWeight: '700',
    color: palette.titleBlue,
    fontVariant: ['tabular-nums'],
    flex: 1,
  },

  accountCard: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    backgroundColor: palette.surface,
    borderRadius: 20,
    padding: 14,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  avatar: {
    width: 42,
    height: 42,
    borderRadius: 21,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  avatarLetter: { color: '#FFFFFF', fontSize: 17, fontWeight: '800' },
  accountName: { fontSize: 14.5, fontWeight: '700', color: palette.ink },
  logoutChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 11,
    paddingVertical: 8,
    borderRadius: 12,
    backgroundColor: palette.dangerBg,
    borderWidth: 1,
    borderColor: palette.dangerBorder,
  },
  logoutChipText: { fontSize: 12.5, fontWeight: '700', color: palette.danger },
});
