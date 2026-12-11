import { StyleSheet, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import { useSession } from './src/hooks/useSession';
import { DashboardScreen } from './src/screens/DashboardScreen';
import { SignInScreen } from './src/screens/SignInScreen';
import { palette } from './src/theme/tokens';

export default function App() {
  const { session, notice, signIn, signOut } = useSession();

  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <SafeAreaView style={s.root} edges={['top', 'bottom']}>
        <View style={s.frame}>
          {session ? (
            <DashboardScreen session={session} logout={signOut} />
          ) : (
            <SignInScreen onLogin={signIn} notice={notice} />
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
