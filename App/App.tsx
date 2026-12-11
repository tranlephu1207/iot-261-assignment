import { useCallback, useState } from 'react';
import { StyleSheet, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { Session } from './coreiot';
import { DashboardScreen } from './src/screens/DashboardScreen';
import { SignInScreen } from './src/screens/SignInScreen';
import { palette } from './src/theme/tokens';

export default function App() {
  const [session, setSession] = useState<Session>();
  const [notice, setNotice] = useState('');
  const logout = useCallback((reason?: string) => {
    setNotice(reason ?? '');
    setSession(undefined);
  }, []);

  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <SafeAreaView style={s.root} edges={['top', 'bottom']}>
        <View style={s.frame}>
          {session ? (
            <DashboardScreen session={session} logout={logout} />
          ) : (
            <SignInScreen onLogin={setSession} notice={notice} />
          )}
        </View>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const s = StyleSheet.create({
  root: { flex: 1, backgroundColor: palette.bg, alignItems: 'center' },
  frame: { width: '100%', maxWidth: 520, flex: 1 },
});
