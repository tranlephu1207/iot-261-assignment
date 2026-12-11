import { ActivityIndicator, Pressable, StyleSheet, Text, View } from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { blueGradientBg, cardShadow, formatShortDateTime, palette } from '../theme/tokens';
import { Banner } from './Banner';

export type FanFeedback = { tone: 'success' | 'danger'; text: string } | null;

export function FanQuickCard({
  fanId,
  fan,
  fanOn,
  fanOff,
  fanSimulated,
  now,
  sending,
  feedback,
  onControl,
}: {
  fanId?: string;
  fan?: { ts: number; value: string | number | boolean };
  fanOn: boolean;
  fanOff: boolean;
  fanSimulated: boolean;
  now: number;
  sending: boolean;
  feedback: FanFeedback;
  onControl: (on: boolean) => void;
}) {
  return (
    <View style={s.card}>
      <View style={s.between}>
        <View style={[s.row, { gap: 12 }]}>
          <View style={[s.iconCircle, fanOn ? s.iconCircleOn : s.iconCircleOff]}>
            <Icon name="wind" size={22} color={fanOn ? '#FFFFFF' : palette.sub} />
          </View>
          <View style={{ gap: 2 }}>
            <Text style={s.heading}>Quạt phòng</Text>
            <Text style={s.caption}>
              {!fanId
                ? 'Chưa tìm thấy Room-Fan'
                : fan
                  ? 'Cập nhật ' + formatShortDateTime(fan.ts)
                  : 'Chờ trạng thái từ thiết bị'}
            </Text>
          </View>
        </View>

        {sending ? (
          <ActivityIndicator color={palette.primary} />
        ) : (
          <View
            style={[
              s.statusPill,
              fanOn
                ? { backgroundColor: palette.primarySoft }
                : { backgroundColor: palette.surfaceMuted },
            ]}
          >
            <View
              style={[
                s.statusDot,
                { backgroundColor: fanOn ? palette.primary : fanOff ? palette.muted : '#D97706' },
              ]}
            />
            <Text style={[s.statusText, { color: fanOn ? palette.titleBlue : palette.sub }]}>
              {fanOn ? 'Đang bật' : fanOff ? 'Đang tắt' : 'Chưa rõ'}
            </Text>
          </View>
        )}
      </View>

      {fan && now - fan.ts > 60000 && (
        <Banner tone="warn" icon="clock" text="Trạng thái đã cũ. Chờ Gateway cập nhật." />
      )}
      {fanSimulated && (
        <Banner tone="danger" icon="alert-triangle" text="Trạng thái này thuộc mẫu mô phỏng." />
      )}

      <View style={s.row}>
        <Pressable
          disabled={sending || !fanId}
          onPress={() => onControl(true)}
          style={({ pressed }) => [
            s.btn,
            s.btnOn,
            (pressed || sending || !fanId) && { opacity: 0.72 },
          ]}
        >
          <Icon name="power" size={16} color="#FFFFFF" />
          <Text style={s.btnOnText}>Bật quạt</Text>
        </Pressable>

        <Pressable
          disabled={sending || !fanId}
          onPress={() => onControl(false)}
          style={({ pressed }) => [
            s.btn,
            s.btnOff,
            fanOff && s.btnOffActive,
            (pressed || sending || !fanId) && { opacity: 0.72 },
          ]}
        >
          <Icon name="power" size={16} color={palette.ink} />
          <Text style={s.btnOffText}>Tắt quạt</Text>
        </Pressable>
      </View>

      {!!feedback && (
        <Banner
          tone={feedback.tone}
          icon={feedback.tone === 'success' ? 'check-circle' : 'alert-circle'}
          text={feedback.text}
        />
      )}

      <View style={[s.row, { gap: 6 }]}>
        <Icon name="info" size={13} color={palette.muted} />
        <Text style={[s.caption, { flex: 1 }]}>
          RuleChain tự động có thể đổi trạng thái ở lần đo tiếp theo.
        </Text>
      </View>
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
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  iconCircle: {
    width: 44,
    height: 44,
    borderRadius: 15,
    alignItems: 'center',
    justifyContent: 'center',
  },
  iconCircleOn: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  iconCircleOff: {
    backgroundColor: palette.surfaceMuted,
  },
  heading: { fontSize: 16.5, fontWeight: '800', color: palette.titleBlue, letterSpacing: -0.3 },
  caption: { fontSize: 12, color: palette.muted, lineHeight: 17 },
  statusPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 999,
  },
  statusDot: { width: 7, height: 7, borderRadius: 99 },
  statusText: { fontSize: 12.5, fontWeight: '700' },
  btn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    height: 46,
    borderRadius: 14,
  },
  btnOn: {
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  btnOnText: { color: '#FFFFFF', fontSize: 15, fontWeight: '700' },
  btnOff: {
    backgroundColor: palette.surfaceMuted,
    borderWidth: 1,
    borderColor: palette.border,
  },
  btnOffActive: { borderColor: palette.borderStrong, backgroundColor: '#E1ECFA' },
  btnOffText: { color: palette.ink, fontSize: 15, fontWeight: '700' },
});
