import { useState } from 'react';
import { Metric, NodeKey } from '../../coreiot';
import { TabKey } from '../theme/tokens';

export function useDashboardView(initialNode: NodeKey) {
  const [tab, setTab] = useState<TabKey>('overview');
  const [node, setNode] = useState<NodeKey>(initialNode);
  const [metric, setMetric] = useState<Metric>('temperature');
  const [hours, setHours] = useState(1);

  return { tab, setTab, node, setNode, metric, setMetric, hours, setHours };
}
