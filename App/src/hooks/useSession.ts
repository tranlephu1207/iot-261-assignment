import { useCallback, useState } from 'react';
import { Session } from '../../coreiot';

export function useSession() {
  const [session, setSession] = useState<Session>();
  const [notice, setNotice] = useState('');
  const signOut = useCallback((reason?: string) => {
    setNotice(reason ?? '');
    setSession(undefined);
  }, []);

  return { session, notice, signIn: setSession, signOut };
}
