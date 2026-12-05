import type {
  Appointment,
  AppointmentCapacity,
  AppointmentInput,
  ChatbotReply,
  Customer,
  Id,
  Mechanic,
  MetricsSummary,
  Notification,
  Order,
  PublicQuote,
  QuickIntakeInput,
  QuickIntakeResponse,
  Quote,
  QuoteDecisionInput,
  QuoteInput,
  Reminder,
  ReminderInput,
  Vehicle,
} from '../types/api';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  });
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Error ${response.status}`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

const json = (method: string, body?: unknown): RequestInit => ({
  method,
  ...(body === undefined ? {} : { body: JSON.stringify(body) }),
});

export const api = {
  metrics: () => request<MetricsSummary>('/api/metrics/summary'),
  mechanics: () => request<Mechanic[]>('/api/mechanics'),
  orders: () => request<Order[]>('/api/orders'),
  quickIntake: (input: QuickIntakeInput) =>
    request<QuickIntakeResponse>('/api/orders/quick-intake', json('POST', input)),
  updateOrderStatus: (id: Id, status: string) =>
    request<Order>(`/api/orders/${id}/status`, json('PATCH', { status })),
  updateOrder: (id: Id, input: Partial<{ mechanic_id: number | null; status: string; notes: string; mileage: number | null; estimated_total: number }>) =>
    request<Order>(`/api/orders/${id}`, json('PATCH', input)),
  customers: () => request<Customer[]>('/api/customers'),
  vehicles: () => request<Vehicle[]>('/api/vehicles'),
  vehicleHistory: (id: Id) => request<Order[]>(`/api/vehicles/${id}/history`),
  quotes: () => request<Quote[]>('/api/quotes'),
  createQuote: (input: QuoteInput) => request<Quote>('/api/quotes', json('POST', input)),
  publicQuote: (token: string) =>
    request<PublicQuote>(`/api/public/quotes/${encodeURIComponent(token)}`),
  decideQuote: (token: string, input: QuoteDecisionInput) =>
    request<PublicQuote>(`/api/public/quotes/${encodeURIComponent(token)}/decision`, json('POST', input)),
  reminders: () => request<Reminder[]>('/api/reminders'),
  createReminder: (input: ReminderInput) =>
    request<Reminder>('/api/reminders', json('POST', input)),
  dispatchDueReminders: () =>
    request<{ dispatched: number }>('/api/reminders/dispatch-due', json('POST')),
  appointments: (date?: string) =>
    request<Appointment[]>(date ? `/api/appointments?date=${encodeURIComponent(date)}` : '/api/appointments'),
  appointmentCapacity: (date?: string) =>
    request<AppointmentCapacity>(
      date ? `/api/appointments/capacity?date=${encodeURIComponent(date)}` : '/api/appointments/capacity',
    ),
  createAppointment: (input: AppointmentInput) =>
    request<Appointment>('/api/appointments', json('POST', input)),
  updateAppointment: (id: Id, input: Partial<Appointment>) =>
    request<Appointment>(`/api/appointments/${id}`, json('PATCH', input)),
  chatbotMessage: (message: string) =>
    request<ChatbotReply>('/api/chatbot/message', json('POST', { message })),
  notifications: () => request<Notification[]>('/api/notifications'),
  testN8n: () =>
    request<{ status: string; event: string; error?: string | null }>('/api/integrations/n8n/test', json('POST')),
};
