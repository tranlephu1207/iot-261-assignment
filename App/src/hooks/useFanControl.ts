import { useState } from 'react';
import { Session, SessionExpired } from '../../coreiot';
import { FanFeedback } from '../components/FanQuickCard';
import { errorMessage } from '../theme/tokens';

export function useFanControl(session: Session, onExpired: () => void, onSettled: () => void) {
  const [sending, setSending] = useState(false);
  const [feedback, setFeedback] = useState<FanFeedback>(null);

  async function controlFan(on: boolean) {
    if (sending) return;
    setSending(true);
    setFeedback(null);
    try {
      await session.setFan(on);
      setFeedback({
        tone: 'success',
        text: 'The gateway confirmed the fan is ' + (on ? 'on' : 'off') + '.',
      });
    } catch (e) {
      if (e instanceof SessionExpired) onExpired();
      else setFeedback({ tone: 'danger', text: errorMessage(e) });
    } finally {
      setSending(false);
      onSettled();
    }
  }

  return { sending, feedback, controlFan };
}
