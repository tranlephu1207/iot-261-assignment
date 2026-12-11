import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import Icon from '@expo/vector-icons/Feather';
import { serverHost, Session } from '../../coreiot';
import { Banner } from '../components/Banner';
import { Brand } from '../components/Brand';
import { Landscape } from '../components/Landscape';
import { useSignInForm } from '../hooks/useSignInForm';
import { blueGradientBg, cardShadow, palette } from '../theme/tokens';

type Props = {
  onLogin: (session: Session) => void;
  notice: string;
};

export function SignInScreen({ onLogin, notice }: Props) {
  const {
    email,
    setEmail,
    password,
    setPassword,
    isPasswordVisible,
    togglePasswordVisible,
    busy,
    error,
    focused,
    focus,
    blur,
    keyboardOpen,
    scrollRef,
    passwordRef,
    focusPassword,
    submit,
  } = useSignInForm(onLogin, notice);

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
                <Text style={s.heroTitle}>Bedroom{'\n'}climate</Text>
                <Text style={s.heroSub}>Watch the sensors and control the fan in real time</Text>
              </View>
            </View>
          </View>
        )}

        <View style={s.card}>
          <View style={{ gap: 5 }}>
            <View style={[s.row, { gap: 8 }]}>
              <View style={s.accent} />
              <Text style={s.cardTitle}>Sign in</Text>
            </View>
            <Text style={s.sub}>Use your CoreIOT account to reach the room devices</Text>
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
                onFocus={() => focus('email')}
                onBlur={() => blur('email')}
                style={s.input}
                keyboardType="email-address"
                autoCapitalize="none"
                autoCorrect={false}
                autoComplete="username"
                placeholder="name@example.com"
                placeholderTextColor="#8AA0BD"
                returnKeyType="next"
                blurOnSubmit={false}
                onSubmitEditing={focusPassword}
              />
            </View>
          </View>

          <View style={s.field}>
            <Text style={s.label}>Password</Text>
            <View style={[s.inputBox, focused === 'password' && s.inputBoxFocused]}>
              <Icon
                name="lock"
                size={18}
                color={focused === 'password' ? palette.primary : palette.muted}
              />
              <TextInput
                ref={passwordRef}
                accessibilityLabel="Password"
                value={password}
                onChangeText={setPassword}
                onFocus={() => focus('password')}
                onBlur={() => blur('password')}
                secureTextEntry={!isPasswordVisible}
                style={s.input}
                autoCapitalize="none"
                autoComplete="current-password"
                placeholder="Your CoreIOT password"
                placeholderTextColor="#8AA0BD"
                returnKeyType="go"
                onSubmitEditing={submit}
              />
              <Pressable
                hitSlop={10}
                accessibilityRole="button"
                accessibilityLabel={isPasswordVisible ? 'Hide password' : 'Show password'}
                onPress={togglePasswordVisible}
              >
                <Icon name={isPasswordVisible ? 'eye-off' : 'eye'} color={palette.sub} size={19} />
              </Pressable>
            </View>
          </View>

          {!!error && <Banner tone="danger" icon="alert-circle" text={error} />}

          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Sign in"
            disabled={busy}
            onPress={submit}
            style={({ pressed }) => [s.primaryBtn, (pressed || busy) && { opacity: 0.85 }]}
          >
            {busy ? (
              <ActivityIndicator color="#FFFFFF" />
            ) : (
              <>
                <Text style={s.primaryBtnText}>Sign in</Text>
                <Icon name="arrow-right" size={18} color="#FFFFFF" />
              </>
            )}
          </Pressable>
        </View>

        <View style={[s.row, { justifyContent: 'center', gap: 6 }]}>
          <Icon name="shield" color={palette.muted} size={13} />
          <Text style={s.footerNote}>Connecting to {serverHost}</Text>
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
