import { Platform } from 'react-native';

export const palette = {
  bg: '#F3F7FD',
  surface: '#FFFFFF',
  surfaceMuted: '#EDF3FC',
  border: '#DCE7F6',
  borderStrong: '#BBD2F2',
  primary: '#1264E8',
  primaryDark: '#0A3FB8',
  primaryDeep: '#072E8A',
  primaryLight: '#1DA4F7',
  primarySoft: '#E8F2FF',
  titleBlue: '#0E4AC2',
  ink: '#0E2244',
  sub: '#4D6588',
  muted: '#7B90B0',
  success: '#0B8E69',
  successBg: '#E6F8F2',
  successBorder: '#B7E9D9',
  danger: '#D13B2E',
  dangerBg: '#FDF0EE',
  dangerBorder: '#F7C9C4',
  warn: '#B86A08',
  warnBg: '#FEF6E8',
  warnBorder: '#F7DDB0',
} as const;

export const blueGradient = {
  from: '#093BB0',
  mid: '#136AE8',
  to: '#1C9BF6',
} as const;

export const blueGradientBg = 'linear-gradient(135deg, #093BB0 0%, #136AE8 55%, #1C9BF6 100%)';

export const metrics = [
  {
    key: 'temperature',
    label: 'Temperature',
    icon: 'thermometer',
    unit: '°C',
    color: '#E06724',
    tint: '#FEF1E8',
  },
  {
    key: 'humidity',
    label: 'Humidity',
    icon: 'droplet',
    unit: '%',
    color: '#1570EF',
    tint: '#E8F2FF',
  },
] as const;

export const STALE_AFTER_MS = 60000;

export type TabKey = 'overview' | 'charts' | 'devices';

export const cardShadow = Platform.select({
  ios: {
    shadowColor: '#0A2D6E',
    shadowOffset: { width: 0, height: 6 },
    shadowOpacity: 0.07,
    shadowRadius: 16,
  },
  android: {
    elevation: 2,
  },
  default: {},
});

export const navShadow = Platform.select({
  ios: {
    shadowColor: '#082563',
    shadowOffset: { width: 0, height: -4 },
    shadowOpacity: 0.08,
    shadowRadius: 16,
  },
  android: {
    elevation: 6,
  },
  default: {},
});

export const errorMessage = (error: unknown) =>
  error instanceof Error ? error.message : 'Please try again.';

export const formatTime = (ts: number) =>
  new Date(ts).toLocaleTimeString('en-GB', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });

export const formatShortDateTime = (ts: number) =>
  new Date(ts).toLocaleString('en-GB', {
    hour: '2-digit',
    minute: '2-digit',
    day: '2-digit',
    month: '2-digit',
  });

export const formatNumber = (value: unknown) =>
  value == null || value === '' || !Number.isFinite(Number(value))
    ? '—'
    : String(Math.round(Number(value) * 10) / 10);
