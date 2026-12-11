import { useEffect, useState } from 'react';
import { Metric, NodeKey, Point, Session, SessionExpired } from '../../coreiot';
import { errorMessage } from '../theme/tokens';

const REFRESH_INTERVAL_MS = 60000;

export function useHistory(
  session: Session,
  node: NodeKey,
  metric: Metric,
  hours: number,
  onExpired: () => void,
) {
  const [points, setPoints] = useState<Point[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [endTime, setEndTime] = useState(Date.now);

  useEffect(() => {
    let active = true;
    async function fetchData() {
      try {
        const data = await session.history(node, metric, hours);
        if (active) {
          setPoints(data);
          setEndTime(Date.now());
          setError('');
        }
      } catch (e) {
        if (!active) return;
        if (e instanceof SessionExpired) onExpired();
        else setError(errorMessage(e));
      } finally {
        if (active) setLoading(false);
      }
    }
    void fetchData();
    const timer = setInterval(fetchData, REFRESH_INTERVAL_MS);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [session, node, metric, hours, onExpired]);

  return { points, error, loading, endTime };
}
