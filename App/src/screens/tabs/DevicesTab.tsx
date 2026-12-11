import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { isSimulatedSample, Series, Session } from '../../../coreiot';
import { Banner } from '../../components/Banner';
import { FanFeedback } from '../../components/FanQuickCard';
import { SectionHeading } from '../../components/SectionHeading';
import {
  blueGradientBg,
  cardShadow,
  formatNumber,
  formatShortDateTime,
  formatTime,
  palette,
  TabKey,
} from '../../theme/tokens';

export function DevicesTab({
  session,
  env,
  envFresh,
  fan,
  fanOn,
  fanOff,
  fanSimulated,
  now,
  sending,
  feedback,
  onControlFan,
  onNavigate,
  onLogout,
}: {
  session: Session;
  env: Series;
  envFresh: boolean;
  fan?: { ts: number; value: string | number | boolean };
  fanOn: boolean;
  fanOff: boolean;
  fanSimulated: boolean;
  now: number;
  sending: boolean;
  feedback: FanFeedback;
  onControlFan: (on: boolean) => void;
  onNavigate: (tab: TabKey) => void;
  onLogout: () => void;
}) {
  const connectedCount = (session.envId ? 1 : 0) + (session.fanId ? 1 : 0);

  return (
    <>
      <View style={[s.console, fanOn ? s.consoleOn : s.consoleOff]}>
        <View style={s.between}>
          <View style={{ gap: 2 }}>
            <Text style={[s.consoleTitle, !fanOn && { color: palette.titleBlue }]}>Quạt phòng</Text>
            <Text style={[s.consoleSub, !fanOn && { color: palette.sub }]}>
              {!session.fanId
                ? 'Chưa tìm thấy Room-Fan'
                : fan
                  ? 'Room-Fan • ' + formatShortDateTime(fan.ts)
                  : 'Room-Fan • Chờ tín hiệu'}
            </Text>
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
                {
                  backgroundColor: fanOn ? '#4ADE80' : fanOff ? palette.muted : '#F59E0B',
                },
              ]}
            />
            <Text style={[s.consoleBadgeText, !fanOn && { color: palette.titleBlue }]}>
              {fanOn ? 'Đang bật' : fanOff ? 'Đang tắt' : 'Chưa rõ'}
            </Text>
          </View>
        </View>

        <View style={s.dialSection}>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={fanOn ? 'Tắt quạt phòng' : 'Bật quạt phòng'}
            disabled={sending || !session.fanId}
            onPress={() => onControlFan(!fanOn)}
            style={({ pressed }) => [
              s.dialOuter,
              fanOn ? s.dialOuterOn : s.dialOuterOff,
              pressed && { transform: [{ scale: 0.96 }] },
              (!session.fanId || sending) && { opacity: 0.72 },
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

          <Text style={[s.dialHint, !fanOn && { color: palette.sub }]}>
            {sending
              ? 'Đang gửi lệnh tới Gateway…'
              : !session.fanId
                ? 'Không có thiết bị điều khiển'
                : fanOn
                  ? 'Chạm nút trung tâm để tắt quạt'
                  : 'Chạm nút trung tâm để bật quạt'}
          </Text>
        </View>

        <View style={[s.switchTrack, !fanOn && s.switchTrackOff]}>
          <Pressable
            disabled={sending || !session.fanId}
            onPress={() => onControlFan(true)}
            style={({ pressed }) => [
              s.switchBtn,
              fanOn && s.switchBtnWhite,
              (pressed || sending || !session.fanId) && { opacity: 0.75 },
            ]}
          >
            <Icon name="wind" size={15} color={fanOn ? palette.primary : palette.titleBlue} />
            <Text style={[s.switchText, { color: fanOn ? palette.primary : palette.titleBlue }]}>
              Bật quạt
            </Text>
          </Pressable>

          <Pressable
            disabled={sending || !session.fanId}
            onPress={() => onControlFan(false)}
            style={({ pressed }) => [
              s.switchBtn,
              fanOff && s.switchBtnDark,
              (pressed || sending || !session.fanId) && { opacity: 0.75 },
            ]}
          >
            <Icon name="power" size={15} color={fanOn || fanOff ? '#FFFFFF' : palette.sub} />
            <Text style={[s.switchText, { color: fanOn || fanOff ? '#FFFFFF' : palette.sub }]}>
              Tắt quạt
            </Text>
          </Pressable>
        </View>

        {fan && now - fan.ts > 60000 && (
          <Banner tone="warn" icon="clock" text="Trạng thái đã cũ. Chờ Gateway cập nhật." />
        )}
        {fanSimulated && (
          <Banner tone="danger" icon="alert-triangle" text="Trạng thái này thuộc mẫu mô phỏng." />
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
            RuleChain có thể tự đổi trạng thái ở lần đo tới
          </Text>
        </View>
      </View>

      <View style={{ gap: 10 }}>
        <SectionHeading
          title="Thiết bị kết nối"
          right={<Text style={s.caption}>{connectedCount}/2 thiết bị</Text>}
        />
        <View style={s.tileGrid}>
          <Pressable
            onPress={() => session.envId && onNavigate('charts')}
            style={({ pressed }) => [s.tile, pressed && { opacity: 0.86 }]}
          >
            <View style={s.between}>
              <View style={[s.tileIconBox, s.tileIconGradient]}>
                <Icon name="cpu" size={19} color="#FFFFFF" />
              </View>
              <View
                style={[
                  s.tileChip,
                  {
                    backgroundColor: !session.envId
                      ? palette.dangerBg
                      : envFresh
                        ? palette.successBg
                        : palette.warnBg,
                  },
                ]}
              >
                <View
                  style={[
                    s.tileDot,
                    {
                      backgroundColor: !session.envId
                        ? palette.danger
                        : envFresh
                          ? palette.success
                          : palette.warn,
                    },
                  ]}
                />
                <Text
                  style={[
                    s.tileChipText,
                    {
                      color: !session.envId
                        ? palette.danger
                        : envFresh
                          ? palette.success
                          : palette.warn,
                    },
                  ]}
                >
                  {!session.envId ? 'Lỗi' : envFresh ? 'Live' : 'Cũ'}
                </Text>
              </View>
            </View>

            <View style={{ gap: 2 }}>
              <Text style={s.tileTitle}>Cảm biến phòng</Text>
              <Text style={s.tileSub} numberOfLines={1}>
                Room-Environment
              </Text>
            </View>

            <View style={s.tileDivider} />

            <View style={s.between}>
              <Text style={s.tileMeta} numberOfLines={1}>
                {formatNumber(isSimulatedSample(env, 'temperature') ? undefined : env.temperature?.[0]?.value)}°C •{' '}
                {formatNumber(isSimulatedSample(env, 'humidity') ? undefined : env.humidity?.[0]?.value)}%
              </Text>
              <Icon name="chevron-right" size={15} color={palette.primary} />
            </View>
          </Pressable>

          <Pressable
            disabled={sending || !session.fanId}
            onPress={() => onControlFan(!fanOn)}
            style={({ pressed }) => [s.tile, pressed && { opacity: 0.86 }]}
          >
            <View style={s.between}>
              <View style={[s.tileIconBox, fanOn ? s.tileIconGradient : s.tileIconSoft]}>
                <Icon name="wind" size={19} color={fanOn ? '#FFFFFF' : palette.primary} />
              </View>
              <View
                style={[
                  s.tileChip,
                  {
                    backgroundColor: !session.fanId
                      ? palette.dangerBg
                      : fanOn
                        ? palette.primarySoft
                        : palette.surfaceMuted,
                  },
                ]}
              >
                <View
                  style={[
                    s.tileDot,
                    {
                      backgroundColor: !session.fanId
                        ? palette.danger
                        : fanOn
                          ? palette.primary
                          : palette.muted,
                    },
                  ]}
                />
                <Text
                  style={[
                    s.tileChipText,
                    {
                      color: !session.fanId
                        ? palette.danger
                        : fanOn
                          ? palette.titleBlue
                          : palette.sub,
                    },
                  ]}
                >
                  {!session.fanId ? 'Lỗi' : fanOn ? 'Bật' : fanOff ? 'Tắt' : 'Chờ'}
                </Text>
              </View>
            </View>

            <View style={{ gap: 2 }}>
              <Text style={s.tileTitle}>Quạt thông gió</Text>
              <Text style={s.tileSub} numberOfLines={1}>
                Room-Fan
              </Text>
            </View>

            <View style={s.tileDivider} />

            <View style={s.between}>
              <Text style={s.tileMeta} numberOfLines={1}>
                {fan ? formatTime(fan.ts) : 'RPC 2 chiều'}
              </Text>
              <Icon name="power" size={14} color={fanOn ? palette.primary : palette.muted} />
            </View>
          </Pressable>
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
            <Text style={s.caption}>CoreIOT • app.coreiot.io</Text>
          </View>
        </View>
        <Pressable
          onPress={onLogout}
          style={({ pressed }) => [s.logoutChip, pressed && { opacity: 0.72 }]}
        >
          <Icon name="log-out" size={14} color={palette.danger} />
          <Text style={s.logoutChipText}>Thoát</Text>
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

  tileGrid: { flexDirection: 'row', gap: 12 },
  tile: {
    flex: 1,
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
