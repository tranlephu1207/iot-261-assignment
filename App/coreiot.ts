const server = 'https://app.coreiot.io/api';
const environment = 'Room-Environment';
const fan = 'Room-Fan';

type Tokens = { token: string; refreshToken: string };
type Device = { name: string; id: { id: string } };
type Point = { ts: number; value: string | number | boolean };
export type Series = Record<string, Point[] | undefined>;
export type Metric = 'temperature' | 'humidity' | 'pm25';
export function isSimulatedSample(series: Series, key: string) {
  const sample = series[key]?.[0];
  const marker = series.simulated?.[0];
  return !!sample && !!marker && sample.ts === marker.ts && String(marker.value) === 'true';
}
export class SessionExpired extends Error {}

async function request<T>(path: string, token?: string, body?: object): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 20000);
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
      if (path === '/auth/login') throw new Error('Kiểm tra lại email và mật khẩu CoreIOT.');
      throw new SessionExpired('Phiên đã hết hạn. Vui lòng đăng nhập lại.');
    }
    if (response.status === 403) throw new Error('Tài khoản chưa được cấp quyền truy cập.');
    if (response.status === 504 || response.status === 408)
      throw new Error('Gateway chưa phản hồi kịp. Kiểm tra lại trạng thái quạt.');
    if (!response.ok) throw new Error('CoreIOT trả về lỗi ' + response.status + '.');
    return await response.json();
  } catch (error) {
    if (controller.signal.aborted) throw new Error('Hết thời gian chờ CoreIOT.');
    if (error instanceof TypeError)
      throw new Error('Không kết nối được CoreIOT. Kiểm tra mạng và thử lại.');
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

export async function login(username: string, password: string) {
  let tokens = await request<Tokens>('/auth/login', undefined, { username, password });
  if (!tokens.token) throw new Error('CoreIOT yêu cầu xác thực bổ sung.');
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
  async function find(name: string) {
    for (let page = 0; ; page++) {
      const result = await call<{ data: Device[]; hasNext: boolean }>(
        scope + '/devices?pageSize=50&page=' + page + '&textSearch=' + encodeURIComponent(name),
      );
      const device = result.data.find((item) => item.name === name);
      if (device || !result.hasNext) return device?.id.id;
    }
  }
  const [envId, fanId] = await Promise.all([find(environment), find(fan)]);
  if (!envId && !fanId)
    throw new Error('Tài khoản chưa thấy Room-Environment hoặc Room-Fan. Kiểm tra quyền thiết bị.');
  const timeseries = (id: string) => '/plugins/telemetry/DEVICE/' + id + '/values/timeseries';
  return {
    username,
    envId,
    fanId,
    async latest() {
      const [env, motor] = await Promise.all([
        envId ? call<Series>(timeseries(envId) + '?keys=temperature,humidity,pm25,simulated') : {},
        fanId ? call<Series>(timeseries(fanId) + '?keys=fan_on,simulated') : {},
      ]);
      return { env: env as Series, motor: motor as Series };
    },
    async history(key: Metric, hours: number) {
      if (!envId) return [];
      const end = Date.now();
      const start = end - hours * 3600000;
      const interval = (end - start) / 60;
      const data = await call<Series>(
        timeseries(envId) +
          '/history?keys=' +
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
    async setFan(on: boolean) {
      if (!fanId) throw new Error('Không tìm thấy Room-Fan.');
      const result = await call<{
        success?: boolean;
        fan_on?: boolean;
        simulated?: boolean;
        error?: string;
      }>('/rpc/twoway/' + fanId, {
        method: 'setFan',
        params: { on },
        timeout: 15000,
        persistent: false,
      });
      if (result?.simulated)
        throw new Error('Gateway trả về phản hồi mô phỏng. Chưa xác nhận được quạt thật.');
      if (result?.success !== true || result.fan_on !== on) {
        throw new Error('Chưa xác nhận trạng thái quạt. ' + (result?.error ?? 'Kiểm tra Gateway.'));
      }
    },
  };
}
export type Session = Awaited<ReturnType<typeof login>>;
