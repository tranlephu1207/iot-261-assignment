import { useCallback, useEffect, useState } from 'react';
import { AppState } from 'react-native';
import { emptySnapshot, Session, SessionExpired, Snapshot } from '../../coreiot';
import { errorMessage } from '../theme/tokens';

const POLL_INTERVAL_MS = 5000;

export function useLatestTelemetry(session: Session, onExpired: () => void) {
  const [data, setData] = useState<Snapshot>(emptySnapshot);
  const [error, setError] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  const [reloadCount, setReloadCount] = useState(0);
  const [now, setNow] = useState(Date.now);

  useEffect(() => {
    let active = true;
    let loading = false;
    async function load() {
      if (loading || AppState.currentState === 'background') return;
      loading = true;
      setNow(Date.now());
      try {
        const result = await session.latest();
        if (active) {
          setData(result);
          setError('');
        }
      } catch (e) {
        if (!active) return;
        if (e instanceof SessionExpired) onExpired();
        else setError(errorMessage(e));
      } finally {
        loading = false;
        if (active) setRefreshing(false);
      }
    }
    void load();
    const timer = setInterval(load, POLL_INTERVAL_MS);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [session, reloadCount, onExpired]);

  const reload = useCallback(() => setReloadCount((n) => n + 1), []);
  const pullToRefresh = useCallback(() => {
    setRefreshing(true);
    reload();
  }, [reload]);

  return { data, error, refreshing, now, reload, pullToRefresh };
}
