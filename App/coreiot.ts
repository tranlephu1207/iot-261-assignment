const DEFAULT_SERVER = 'https://app.coreiot.io/api';
const server = process.env.EXPO_PUBLIC_COREIOT_URL ?? DEFAULT_SERVER;
const FAN_DEVICE = 'Room-Fan';
const AI_DEVICE = 'Room-AI';
const REQUEST_TIMEOUT_MS = 20000;
const RPC_TIMEOUT_MS = 15000;
const HISTORY_BUCKETS = 60;
const ENV_KEYS = 'temperature,humidity,tinyml_anomaly,tinyml_score,simulated';

export const serverHost = server.replace(/^https?:\/\//, '').split('/')[0];

export const nodes = [
  { key: 'node1', label: 'Node 1', device: 'Room-Environment', aiPrefix: 'env_01' },
  { key: 'node2', label: 'Node 2', device: 'Room-Environment-2', aiPrefix: 'env_02' },
] as const;
export type NodeKey = (typeof nodes)[number]['key'];
export type Metric = 'temperature' | 'humidity';
export type Verdict = 'normal' | 'anomaly';

type Tokens = { token: string; refreshToken: string };
type Device = { name: string; id: { id: string } };
export type Point = { ts: number; value: string | number | boolean };
export type Series = Record<string, Point[] | undefined>;
export type Alarm = { type: string; createdTime: number };
export type Snapshot = {
  env: Record<NodeKey, Series>;
  motor: Series;
  ai: Series;
  alarms: Record<NodeKey, Alarm | undefined>;
};

export const emptySnapshot: Snapshot = {
  env: { node1: {}, node2: {} },
  motor: {},
  ai: {},
  alarms: { node1: undefined, node2: undefined },
};

export function isSimulatedSample(series: Series, key: string): boolean {
  const sample = series[key]?.[0];
  const marker = series.simulated?.[0];
  return !!sample && !!marker && sample.ts === marker.ts && String(marker.value) === 'true';
}

export function verdict(series: Series, key: string): Verdict | undefined {
  const value = series[key]?.[0]?.value;
  if (value == null || value === '') return undefined;
  if (Number(value) === 1) return 'anomaly';
  if (Number(value) === 0) return 'normal';
  return undefined;
}

export function newestSampleTs(series: Series): number {
  return Math.max(series.temperature?.[0]?.ts ?? 0, series.humidity?.[0]?.ts ?? 0);
}

export class SessionExpired extends Error {}

async function request<T>(path: string, token?: string, body?: object): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch(server + path, {
      method: body ? 'POST' : 'GET',
      headers: {
        ...(token && { 'X-Authorization': 'Bearer ' + token }),
        ...(body && { 'Content-Type': 'application/json' }),
      },
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
    if (response.status === 401) {
      if (path === '/auth/login') throw new Error('Check your CoreIOT email and password.');
      throw new SessionExpired('Your session has expired. Please sign in again.');
    }
    if (response.status === 403) throw new Error('This account has no access to that resource.');
    if (response.status === 504 || response.status === 408)
      throw new Error('The gateway did not answer in time. Check the fan state.');
    if (!response.ok) throw new Error('CoreIOT returned error ' + response.status + '.');
    const text = await response.text();
    try {
      return JSON.parse(text);
    } catch {
      throw new Error('CoreIOT sent an unreadable reply.');
    }
  } catch (error) {
    if (controller.signal.aborted) throw new Error('CoreIOT took too long to answer.');
    if (error instanceof TypeError)
      throw new Error('Cannot reach CoreIOT. Check the network and try again.');
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

export async function login(username: string, password: string) {
  let tokens = await request<Tokens>('/auth/login', undefined, { username, password });
  if (!tokens.token) throw new Error('CoreIOT asks for an extra verification step.');
  let refreshing: Promise<Tokens> | undefined;
  async function call<T>(path: string, body?: object): Promise<T> {
    const current = tokens.token;
    try {
      return await request<T>(path, current, body);
    } catch (error) {
      if (!(error instanceof SessionExpired)) throw error;
      if (tokens.token === current) {
        refreshing ??= request<Tokens>('/auth/token', undefined, {
          refreshToken: tokens.refreshToken,
        }).finally(() => {
          refreshing = undefined;
        });
        tokens = await refreshing;
      }
      return request<T>(path, tokens.token, body);
    }
  }

  const user = await call<{ authority: string; customerId?: { id: string } }>('/auth/user');
  const scope = user.authority === 'CUSTOMER_USER' ? '/customer/' + user.customerId?.id : '/tenant';
  async function find(name: string): Promise<string | undefined> {
    for (let page = 0; ; page++) {
      const result = await call<{ data: Device[]; hasNext: boolean }>(
        scope + '/devices?pageSize=50&page=' + page + '&textSearch=' + encodeURIComponent(name),
      );
      const device = result.data.find((item) => item.name === name);
      if (device || !result.hasNext) return device?.id.id;
    }
  }
  const [node1, node2, fanId, aiId] = await Promise.all([
    find(nodes[0].device),
    find(nodes[1].device),
    find(FAN_DEVICE),
    find(AI_DEVICE),
  ]);
  const nodeIds: Record<NodeKey, string | undefined> = { node1, node2 };
  if (!node1 && !node2 && !fanId)
    throw new Error('This account cannot see the room devices. Check the device permissions.');

  const timeseries = (id: string) => '/plugins/telemetry/DEVICE/' + id + '/values/timeseries';
  async function read(id: string | undefined, keys: string): Promise<Series> {
    if (!id) return {};
    const raw = await call<Record<string, { ts: number; value: Point['value'] | null }[]>>(
      timeseries(id) + '?keys=' + keys,
    );
    // ThingsBoard answers a key the device never sent with { ts: now, value: null }.
    return Object.fromEntries(
      Object.entries(raw).filter(([, points]) => points?.[0]?.value != null),
    ) as Series;
  }

  async function activeAlarm(id: string | undefined): Promise<Alarm | undefined> {
    if (!id) return undefined;
    try {
      const page = await call<{ data: Alarm[] }>(
        '/alarm/DEVICE/' +
          id +
          '?searchStatus=ACTIVE&pageSize=1&page=0&sortProperty=createdTime&sortOrder=DESC',
      );
      const alarm = page.data?.[0];
      return alarm && { type: alarm.type, createdTime: alarm.createdTime };
    } catch (error) {
      if (error instanceof SessionExpired) throw error;
      // A customer account may lack alarm permission; readings must still show.
      return undefined;
    }
  }

  return {
    username,
    nodeIds,
    fanId,
    aiId,
    async latest(): Promise<Snapshot> {
      const aiKeys = nodes.map((n) => `${n.aiPrefix}_anomaly,${n.aiPrefix}_score`).join(',');
      const [env1, env2, motor, ai, alarm1, alarm2] = await Promise.all([
        read(node1, ENV_KEYS),
        read(node2, ENV_KEYS),
        read(fanId, 'fan_on,simulated'),
        read(aiId, aiKeys),
        activeAlarm(node1),
        activeAlarm(node2),
      ]);
      return {
        env: { node1: env1, node2: env2 },
        motor,
        ai,
        alarms: { node1: alarm1, node2: alarm2 },
      };
    },
    async history(node: NodeKey, key: Metric, hours: number): Promise<Point[]> {
      const id = nodeIds[node];
      if (!id) return [];
      const end = Date.now();
      const start = end - hours * 3600000;
      const interval = (end - start) / HISTORY_BUCKETS;
      const data = await call<Series>(
        timeseries(id) +
          '?keys=' +
          key +
          '&startTs=' +
          start +
          '&endTs=' +
          end +
          '&interval=' +
          interval +
          '&agg=AVG&limit=100&orderBy=ASC',
      );
      return (data[key] ?? []).filter(
        (p) => p.value !== '' && p.value != null && Number.isFinite(Number(p.value)),
      );
    },
    async setFan(on: boolean): Promise<void> {
      if (!fanId) throw new Error('Room-Fan was not found.');
      const result = await call<{
        success?: boolean;
        fan_on?: boolean;
        simulated?: boolean;
        error?: string;
      }>('/rpc/twoway/' + fanId, {
        method: 'setFan',
        params: { on },
        timeout: RPC_TIMEOUT_MS,
        persistent: false,
      });
      if (result?.simulated)
        throw new Error('The gateway sent a simulated reply. The real fan is not confirmed.');
      if (result?.success !== true || result.fan_on !== on) {
        throw new Error(
          'The fan state was not confirmed (' + (result?.error ?? 'check the gateway') + ').',
        );
      }
    },
  };
}
export type Session = Awaited<ReturnType<typeof login>>;
