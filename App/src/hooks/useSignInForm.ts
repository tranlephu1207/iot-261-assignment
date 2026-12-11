import { ComponentRef, useEffect, useRef, useState } from 'react';
import { Keyboard, Platform, ScrollView, TextInput } from 'react-native';
import { login, Session } from '../../coreiot';
import { errorMessage } from '../theme/tokens';

const KEYBOARD_SCROLL_DELAY_MS = 80;
const FOCUS_SCROLL_DELAY_MS = 120;

export type SignInField = 'email' | 'password';

export function useSignInForm(onLogin: (session: Session) => void, notice: string) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isPasswordVisible, setPasswordVisible] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(notice);
  const [focused, setFocused] = useState<SignInField | null>(null);
  const [keyboardOpen, setKeyboardOpen] = useState(false);
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const passwordRef = useRef<ComponentRef<typeof TextInput>>(null);

  useEffect(() => {
    const showEvent = Platform.OS === 'ios' ? 'keyboardWillShow' : 'keyboardDidShow';
    const hideEvent = Platform.OS === 'ios' ? 'keyboardWillHide' : 'keyboardDidHide';
    const showSub = Keyboard.addListener(showEvent, () => {
      setKeyboardOpen(true);
      setTimeout(
        () => scrollRef.current?.scrollToEnd({ animated: true }),
        KEYBOARD_SCROLL_DELAY_MS,
      );
    });
    const hideSub = Keyboard.addListener(hideEvent, () => setKeyboardOpen(false));
    return () => {
      showSub.remove();
      hideSub.remove();
    };
  }, []);

  function focus(field: SignInField) {
    setFocused(field);
    setTimeout(() => scrollRef.current?.scrollToEnd({ animated: true }), FOCUS_SCROLL_DELAY_MS);
  }

  function blur(field: SignInField) {
    setFocused((current) => (current === field ? null : current));
  }

  async function submit() {
    if (busy) return;
    if (!email.trim() || !password) {
      setError('Enter your CoreIOT email and password to continue.');
      return;
    }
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

  return {
    email,
    setEmail,
    password,
    setPassword,
    isPasswordVisible,
    togglePasswordVisible: () => setPasswordVisible((visible) => !visible),
    busy,
    error,
    focused,
    focus,
    blur,
    keyboardOpen,
    scrollRef,
    passwordRef,
    focusPassword: () => passwordRef.current?.focus(),
    submit,
  };
}
