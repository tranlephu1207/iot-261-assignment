import { ComponentRef, useEffect, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Keyboard,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { login, Session } from '../../coreiot';
import { Banner } from '../components/Banner';
import { Brand } from '../components/Brand';
import { Landscape } from '../components/Landscape';
import { blueGradientBg, cardShadow, errorMessage, palette } from '../theme/tokens';

export function SignInScreen({
  onLogin,
  notice,
}: {
  onLogin: (session: Session) => void;
  notice: string;
}) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(notice);
  const [focused, setFocused] = useState<'email' | 'password' | null>(null);
  const [keyboardOpen, setKeyboardOpen] = useState(false);
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const passwordRef = useRef<ComponentRef<typeof TextInput>>(null);

  useEffect(() => {
    const showEvent = Platform.OS === 'ios' ? 'keyboardWillShow' : 'keyboardDidShow';
    const hideEvent = Platform.OS === 'ios' ? 'keyboardWillHide' : 'keyboardDidHide';
    const showSub = Keyboard.addListener(showEvent, () => {
      setKeyboardOpen(true);
      setTimeout(() => scrollRef.current?.scrollToEnd({ animated: true }), 80);
    });
    const hideSub = Keyboard.addListener(hideEvent, () => {
      setKeyboardOpen(false);
    });
    return () => {
      showSub.remove();
      hideSub.remove();
    };
  }, []);

  function focusScroll() {
    setTimeout(() => scrollRef.current?.scrollToEnd({ animated: true }), 120);
  }

  async function submit() {
    if (busy) return;
    if (!email.trim() || !password) return setError('Điền email và mật khẩu CoreIOT để tiếp tục.');
    Keyboard.dismiss();
    setBusy(true);
    setError('');
    try {
      onLogin(await login(email.trim(), password));
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView style={s.flex} behavior="padding">
      <ScrollView
        ref={scrollRef}
        contentContainerStyle={[s.login, keyboardOpen && s.loginKeyboardOpen]}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <View style={s.between}>
          <Brand subtitle="CoreIOT Smart Room" />
          <View style={s.serverBadge}>
            <View style={s.onlineDot} />
            <Text style={s.serverBadgeText}>CoreIOT</Text>
          </View>
        </View>

        {!keyboardOpen && (
          <View style={s.hero}>
            <Landscape />
            <View style={s.heroContent}>
              <View style={s.heroPill}>
                <Icon name="activity" size={12} color="#FFFFFF" />
                <Text style={s.heroPillText}>CoreIOT Cloud</Text>
              </View>
              <View style={{ gap: 4 }}>
                <Text style={s.heroTitle}>Không khí{'\n'}phòng học</Text>
                <Text style={s.heroSub}>Theo dõi cảm biến & điều khiển quạt theo thời gian thực</Text>
              </View>
            </View>
          </View>
        )}

        <View style={s.card}>
          <View style={{ gap: 5 }}>
            <View style={[s.row, { gap: 8 }]}>
              <View style={s.accent} />
              <Text style={s.cardTitle}>Đăng nhập</Text>
            </View>
            <Text style={s.sub}>Dùng tài khoản CoreIOT của bạn để kết nối thiết bị</Text>
          </View>

          <View style={s.field}>
            <Text style={s.label}>Email</Text>
            <View style={[s.inputBox, focused === 'email' && s.inputBoxFocused]}>
              <Icon
                name="mail"
                size={18}
                color={focused === 'email' ? palette.primary : palette.muted}
              />
              <TextInput
                accessibilityLabel="Email"
                value={email}
                onChangeText={setEmail}
                onFocus={() => {
                  setFocused('email');
                  focusScroll();
                }}
                onBlur={() => setFocused((f) => (f === 'email' ? null : f))}
                style={s.input}
                keyboardType="email-address"
                autoCapitalize="none"
                autoCorrect={false}
                autoComplete="username"
                placeholder="name@example.com"
                placeholderTextColor="#8AA0BD"
                returnKeyType="next"
                blurOnSubmit={false}
                onSubmitEditing={() => passwordRef.current?.focus()}
              />
            </View>
          </View>

          <View style={s.field}>
            <Text style={s.label}>Mật khẩu</Text>
            <View style={[s.inputBox, focused === 'password' && s.inputBoxFocused]}>
              <Icon
                name="lock"
                size={18}
                color={focused === 'password' ? palette.primary : palette.muted}
              />
              <TextInput
                ref={passwordRef}
                accessibilityLabel="Mật khẩu"
                value={password}
                onChangeText={setPassword}
                onFocus={() => {
                  setFocused('password');
                  focusScroll();
                }}
                onBlur={() => setFocused((f) => (f === 'password' ? null : f))}
                secureTextEntry={!show}
                style={s.input}
                autoCapitalize="none"
                autoComplete="current-password"
                placeholder="Nhập mật khẩu CoreIOT"
                placeholderTextColor="#8AA0BD"
                returnKeyType="go"
                onSubmitEditing={submit}
              />
              <Pressable
                hitSlop={10}
                accessibilityLabel={show ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                onPress={() => setShow(!show)}
              >
                <Icon name={show ? 'eye-off' : 'eye'} color={palette.sub} size={19} />
              </Pressable>
            </View>
          </View>

          {!!error && <Banner tone="danger" icon="alert-circle" text={error} />}

          <Pressable
            accessibilityRole="button"
            disabled={busy}
            onPress={submit}
            style={({ pressed }) => [s.primaryBtn, (pressed || busy) && { opacity: 0.85 }]}
          >
            {busy ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <>
                <Text style={s.primaryBtnText}>Đăng nhập</Text>
                <Icon name="arrow-right" size={18} color="#FFFFFF" />
              </>
            )}
          </Pressable>
        </View>

        <View style={[s.row, { justifyContent: 'center', gap: 6 }]}>
          <Icon name="shield" color={palette.muted} size={13} />
          <Text style={s.footerNote}>Kết nối bảo mật tới app.coreiot.io</Text>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const s = StyleSheet.create({
  flex: { flex: 1 },
  row: { flexDirection: 'row', gap: 10, alignItems: 'center' },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 },
  login: {
    flexGrow: 1,
    justifyContent: 'center',
    gap: 18,
    paddingHorizontal: 20,
    paddingTop: 14,
    paddingBottom: 28,
  },
  loginKeyboardOpen: {
    justifyContent: 'flex-start',
    paddingTop: 12,
    paddingBottom: 24,
    gap: 14,
  },
  serverBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.border,
    paddingHorizontal: 11,
    paddingVertical: 6,
    borderRadius: 999,
  },
  onlineDot: { width: 7, height: 7, borderRadius: 99, backgroundColor: palette.primary },
  serverBadgeText: { fontSize: 12, fontWeight: '700', color: palette.titleBlue },
  hero: {
    overflow: 'hidden',
    borderRadius: 24,
    height: 158,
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
  heroPill: {
    alignSelf: 'flex-start',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: palette.primaryDeep,
    paddingHorizontal: 11,
    paddingVertical: 5,
    borderRadius: 999,
  },
  heroPillText: { fontSize: 12, fontWeight: '700', color: '#FFFFFF' },
  heroTitle: {
    fontSize: 26,
    lineHeight: 31,
    fontWeight: '800',
    color: '#FFFFFF',
    letterSpacing: -0.6,
  },
  heroSub: { fontSize: 13, color: '#D7ECFF', fontWeight: '500' },
  card: {
    backgroundColor: palette.surface,
    borderRadius: 24,
    padding: 20,
    gap: 16,
    borderWidth: 1,
    borderColor: palette.border,
    ...cardShadow,
  },
  accent: {
    width: 4,
    height: 20,
    borderRadius: 99,
    backgroundColor: palette.primary,
    backgroundImage: blueGradientBg,
  },
  cardTitle: { fontSize: 22, fontWeight: '800', letterSpacing: -0.5, color: palette.titleBlue },
  sub: { fontSize: 14, color: palette.sub, lineHeight: 20 },
  field: { gap: 7 },
  label: { fontSize: 13.5, fontWeight: '700', color: palette.ink },
  inputBox: {
    backgroundColor: '#F7FAFE',
    borderWidth: 1.5,
    borderColor: palette.border,
    borderRadius: 15,
    paddingHorizontal: 14,
    flexDirection: 'row',
    gap: 11,
    alignItems: 'center',
  },
  inputBoxFocused: {
    backgroundColor: '#FFFFFF',
    borderColor: palette.primary,
  },
  input: { fontSize: 15.5, flex: 1, minWidth: 0, height: 50, color: palette.ink },
  primaryBtn: {
    borderRadius: 15,
    height: 52,
    justifyContent: 'center',
    alignItems: 'center',
    flexDirection: 'row',
    gap: 8,
    marginTop: 2,
    backgroundColor: palette.primaryDark,
    backgroundImage: blueGradientBg,
  },
  primaryBtnText: { color: '#FFFFFF', fontSize: 15.5, fontWeight: '700' },
  footerNote: { fontSize: 12.5, color: palette.muted },
});
