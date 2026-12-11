import assert from 'node:assert/strict';
import { afterEach, test } from 'node:test';
import { isSimulatedSample, login, newestSampleTs, SessionExpired, verdict } from './coreiot.ts';

type Reply = { status?: number; body?: unknown; raw?: string };
type Handler = (url: string, init: RequestInit) => Reply | undefined;

const DEVICES: Record<string, string> = {
  'Room-Environment': 'env-1',
  'Room-Environment-2': 'env-2',
  'Room-Fan': 'fan-1',
  'Room-AI': 'ai-1',
};
const realFetch = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = realFetch;
});

function mockCoreIot(override: Handler = () => undefined, devices = DEVICES) {
  const calls: { url: string; init: RequestInit }[] = [];
  globalThis.fetch = (async (input: string, init: RequestInit = {}) => {
    const url = String(input);
    calls.push({ url, init });
    const reply = override(url, init) ?? defaultReply(url, devices);
    const text = reply.raw ?? JSON.stringify(reply.body ?? {});
    return new Response(text, { status: reply.status ?? 200 });
  }) as typeof fetch;
  return calls;
}

function defaultReply(url: string, devices: Record<string, string>): Reply {
  if (url.endsWith('/auth/login')) return { body: { token: 't1', refreshToken: 'r1' } };
  if (url.endsWith('/auth/user')) return { body: { authority: 'TENANT_ADMIN' } };
  if (url.includes('/tenant/devices')) {
    const search = decodeURIComponent(url.split('textSearch=')[1]);
    const data = Object.entries(devices)
      .filter(([name]) => name.includes(search))
      .map(([name, id]) => ({ name, id: { id } }));
    return { body: { data, hasNext: false } };
  }
  if (url.includes('/alarm/DEVICE/')) return { body: { data: [] } };
  return { body: {} };
}

test('marks a sample as simulated only when the marker shares its timestamp', () => {
  const series = {
    temperature: [{ ts: 100, value: '31' }],
    humidity: [{ ts: 200, value: '60' }],
    simulated: [{ ts: 100, value: 'true' }],
  };

  assert.equal(isSimulatedSample(series, 'temperature'), true);
  assert.equal(isSimulatedSample(series, 'humidity'), false);
  assert.equal(isSimulatedSample(series, 'missing'), false);
});

test('reads an anomaly flag as a verdict and ignores unknown values', () => {
  const series = {
    normal: [{ ts: 1, value: '0' }],
    anomaly: [{ ts: 1, value: 1 }],
    broken: [{ ts: 1, value: 'n/a' }],
  };

  assert.equal(verdict(series, 'normal'), 'normal');
  assert.equal(verdict(series, 'anomaly'), 'anomaly');
  assert.equal(verdict(series, 'broken'), undefined);
  assert.equal(verdict(series, 'missing'), undefined);
});

test('returns the newest temperature or humidity timestamp, or 0 without samples', () => {
  const series = { temperature: [{ ts: 100, value: 1 }], humidity: [{ ts: 250, value: 2 }] };

  assert.equal(newestSampleTs(series), 250);
  assert.equal(newestSampleTs({}), 0);
});

test('matches devices by exact name so Node 1 is not confused with Node 2', async () => {
  mockCoreIot();

  const session = await login('user@example.com', 'secret');

  assert.deepEqual(session.nodeIds, { node1: 'env-1', node2: 'env-2' });
  assert.equal(session.fanId, 'fan-1');
  assert.equal(session.aiId, 'ai-1');
});

test('signs in with only the fan visible and reports the nodes as missing', async () => {
  mockCoreIot(undefined, { 'Room-Fan': 'fan-1' });

  const session = await login('user@example.com', 'secret');

  assert.deepEqual(session.nodeIds, { node1: undefined, node2: undefined });
});

test('rejects the sign-in when the account sees none of the devices', async () => {
  mockCoreIot(undefined, {});

  await assert.rejects(login('user@example.com', 'secret'), /cannot see/);
});

test('reports wrong credentials on a 401 from the login endpoint', async () => {
  mockCoreIot((url) => (url.endsWith('/auth/login') ? { status: 401 } : undefined));

  await assert.rejects(login('user@example.com', 'bad'), /email and password/);
});

test('refreshes an expired token once for concurrent requests and retries them', async () => {
  let expired = false;
  const calls = mockCoreIot((url, init) => {
    const auth = (init.headers as Record<string, string>)['X-Authorization'];
    if (url.endsWith('/auth/token')) return { body: { token: 't2', refreshToken: 'r2' } };
    if (expired && auth === 'Bearer t1') return { status: 401 };
    return undefined;
  });
  const session = await login('user@example.com', 'secret');
  expired = true;

  const snapshot = await session.latest();

  assert.equal(calls.filter((c) => c.url.endsWith('/auth/token')).length, 1);
  assert.deepEqual(snapshot.motor, {});
});

test('ends the session when the refresh token is rejected too', async () => {
  let expired = false;
  mockCoreIot((url) => (expired && !url.endsWith('/auth/login') ? { status: 401 } : undefined));
  const session = await login('user@example.com', 'secret');
  expired = true;

  await assert.rejects(session.latest(), SessionExpired);
});

test('collects telemetry per node and the active alarm of each node', async () => {
  mockCoreIot((url) => {
    if (url.includes('/DEVICE/env-1/values'))
      return { body: { temperature: [{ ts: 5, value: '31.2' }] } };
    if (url.includes('/alarm/DEVICE/env-1'))
      return { body: { data: [{ type: 'ROOM_OVERHEAT', createdTime: 4 }] } };
    return undefined;
  });
  const session = await login('user@example.com', 'secret');

  const snapshot = await session.latest();

  assert.equal(snapshot.env.node1.temperature?.[0].value, '31.2');
  assert.deepEqual(snapshot.env.node2, {});
  assert.deepEqual(snapshot.alarms, {
    node1: { type: 'ROOM_OVERHEAT', createdTime: 4 },
    node2: undefined,
  });
});

test('drops keys the device never sent, which ThingsBoard returns as null at the current time', async () => {
  mockCoreIot((url) =>
    url.includes('/DEVICE/env-2/values')
      ? {
          body: {
            temperature: [{ ts: 5, value: '27.1' }],
            humidity: [{ ts: 999, value: null }],
            tinyml_anomaly: [{ ts: 999, value: null }],
          },
        }
      : undefined,
  );
  const session = await login('user@example.com', 'secret');

  const snapshot = await session.latest();

  assert.deepEqual(snapshot.env.node2, { temperature: [{ ts: 5, value: '27.1' }] });
  assert.equal(newestSampleTs(snapshot.env.node2), 5);
});

test('keeps telemetry when the alarm endpoint fails', async () => {
  mockCoreIot((url) => (url.includes('/alarm/DEVICE/') ? { status: 500 } : undefined));
  const session = await login('user@example.com', 'secret');

  const snapshot = await session.latest();

  assert.deepEqual(snapshot.alarms, { node1: undefined, node2: undefined });
});

test('requests history for the chosen node and drops non-numeric points', async () => {
  const calls = mockCoreIot((url) =>
    url.includes('/values/timeseries?keys=humidity&startTs')
      ? {
          body: {
            humidity: [
              { ts: 1, value: '60.5' },
              { ts: 2, value: '' },
            ],
          },
        }
      : undefined,
  );
  const session = await login('user@example.com', 'secret');

  const points = await session.history('node2', 'humidity', 1);

  assert.deepEqual(points, [{ ts: 1, value: '60.5' }]);
  assert.ok(calls.at(-1)!.url.includes('/DEVICE/env-2/'));
});

test('confirms a fan command only when the gateway reports the requested state', async () => {
  let reply: unknown = { success: true, fan_on: true };
  const calls = mockCoreIot((url) => (url.includes('/rpc/twoway/') ? { body: reply } : undefined));
  const session = await login('user@example.com', 'secret');

  await session.setFan(true);
  assert.deepEqual(JSON.parse(String(calls.at(-1)!.init.body)).params, { on: true });

  reply = { success: true, fan_on: false };
  await assert.rejects(session.setFan(true), /not confirmed/);
  reply = { success: false, error: 'fan_unreachable' };
  await assert.rejects(session.setFan(true), /fan_unreachable/);
  reply = { success: true, fan_on: true, simulated: true };
  await assert.rejects(session.setFan(true), /simulated/);
});

test('turns an empty reply into a readable error', async () => {
  mockCoreIot((url) => (url.includes('/rpc/twoway/') ? { raw: '' } : undefined));
  const session = await login('user@example.com', 'secret');

  await assert.rejects(session.setFan(true), /unreadable reply/);
});
