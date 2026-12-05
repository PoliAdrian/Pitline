import { APP_CURRENCY, APP_LOCALE } from './config/brand';
import type { AppointmentStatus, QuoteLineItem, RepairStatus } from './types/api';

export const money = (value?: number | null) =>
  new Intl.NumberFormat(APP_LOCALE, {
    style: 'currency',
    currency: APP_CURRENCY,
  }).format(value ?? 0);

export const dateLabel = (value?: string | null) => {
  if (!value) return '—';
  const parsed = value.length === 10 ? new Date(`${value}T00:00:00`) : new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return new Intl.DateTimeFormat(APP_LOCALE, { dateStyle: 'medium' }).format(parsed);
};

export const timeLabel = (value?: string | null) => {
  if (!value) return '—';
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return new Intl.DateTimeFormat(APP_LOCALE, {
    day: '2-digit',
    month: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(parsed);
};

export const timeOpen = (value?: string | null) => {
  if (!value) return '—';
  const diffMs = Math.max(0, Date.now() - new Date(value).getTime());
  const totalMinutes = Math.floor(diffMs / 60000);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  if (hours >= 24) {
    return `${Math.floor(hours / 24)}d ${hours % 24}h`;
  }
  return `${hours}h ${minutes}m`;
};

export const REPAIR_STATUS_LABELS: Record<RepairStatus, string> = {
  pendiente: 'Pendiente',
  en_revision: 'En revisión',
  esperando_piezas: 'Esperando piezas',
  completado: 'Completado',
  entregado: 'Entregado',
};

export const APPOINTMENT_STATUS_LABELS: Record<AppointmentStatus, string> = {
  solicitada: 'Solicitada',
  confirmada: 'Confirmada',
  en_taller: 'En taller',
  cancelada: 'Cancelada',
};

export const COMPONENT_OPTIONS: Array<{ value: string; label: string }> = [
  { value: 'pastillas_freno', label: 'Pastillas de freno' },
  { value: 'neumaticos', label: 'Neumáticos' },
  { value: 'bateria', label: 'Batería' },
  { value: 'correa', label: 'Correa' },
  { value: 'aceite', label: 'Aceite' },
  { value: 'otro', label: 'Otro' },
];

export const componentLabel = (value: string) =>
  COMPONENT_OPTIONS.find((item) => item.value === value)?.label ?? value;

export const quoteItemLabel = (item: QuoteLineItem) =>
  item.concept || item.description || 'Partida';

export const quoteItemAmount = (item: QuoteLineItem) =>
  item.subtotal ?? item.amount ?? (item.unit_price ?? 0) * (item.quantity ?? 1);
