export type Id = number | string;

export type RepairStatus =
  | 'pendiente'
  | 'en_revision'
  | 'esperando_piezas'
  | 'completado'
  | 'entregado';

export type QuoteStatus = 'pendiente' | 'aprobado' | 'rechazado';

export type AppointmentStatus =
  | 'solicitada'
  | 'confirmada'
  | 'en_taller'
  | 'cancelada';

export type PreventiveComponent =
  | 'pastillas_freno'
  | 'neumaticos'
  | 'bateria'
  | 'correa'
  | 'aceite'
  | 'otro';

export interface Customer {
  id: number;
  name: string;
  phone: string;
  email?: string | null;
  telegram_chat_id?: string | null;
  created_at?: string;
}

export interface Vehicle {
  id: number;
  customer_id?: number;
  license_plate: string;
  model: string;
  brand?: string | null;
  year?: number | null;
  current_mileage?: number | null;
  notes?: string | null;
  created_at?: string;
}

export interface Mechanic {
  id: number;
  name: string;
  specialty?: string;
  phone?: string;
  active?: boolean;
  active_workload?: number;
}

export interface Order {
  id: number;
  vehicle_id: number;
  customer_id: number;
  mechanic_id: number | null;
  status: RepairStatus;
  opened_at: string;
  updated_at: string;
  delivered_at?: string | null;
  mileage?: number | null;
  parts_replaced: string[];
  notes: string;
  estimated_total: number;
  customer: { id: number; name: string; phone: string };
  vehicle: { id: number; license_plate: string; model: string; brand?: string | null };
  mechanic?: { id: number; name: string } | null;
}

export interface QuickIntakeResponse {
  customer: Customer;
  vehicle: Vehicle;
  order: Order;
  created: boolean;
}

export interface MechanicWorkload {
  mechanic_id: number;
  name: string;
  specialty: string;
  workload: number;
}

export interface MetricsSummary {
  active_total?: number;
  active_vehicles_by_status?: Partial<Record<RepairStatus, number>>;
  workload_per_mechanic?: MechanicWorkload[];
  pending_quotes_count?: number;
  pending_quotes_value?: number;
  completed_jobs_this_month?: number;
  estimated_monthly_revenue?: number;
  pipeline_value?: number;
  due_reminders_count?: number;
  todays_appointments_count?: number;
}

export interface QuoteLineItem {
  concept?: string;
  description?: string;
  quantity?: number;
  unit_price?: number;
  subtotal?: number;
  amount?: number;
}

export interface Quote {
  id: number;
  order_id: number;
  token: string;
  approval_url?: string;
  description: string;
  items: QuoteLineItem[];
  estimated_cost: number;
  status: QuoteStatus;
  customer_comment?: string | null;
  created_at: string;
  responded_at?: string | null;
  customer: { id: number; name: string; phone?: string };
  vehicle: { id: number; license_plate: string; model: string };
}

export interface PublicQuote extends Quote {
  app_name?: string;
}

export interface Reminder {
  id: number;
  vehicle_id: number;
  customer_id: number;
  component: string;
  condition_notes: string;
  due_date: string;
  status: string;
  sent_at?: string | null;
  created_at?: string;
  customer?: { id: number; name: string; phone: string };
  vehicle?: { id: number; license_plate: string; model: string };
}

export interface Appointment {
  id: number;
  appointment_date: string;
  time_slot: string;
  customer_name: string;
  phone: string;
  license_plate?: string | null;
  vehicle_model?: string | null;
  service_type: string;
  status: AppointmentStatus;
  mechanic_id?: number | null;
  notes?: string;
}

export interface AppointmentCapacity {
  date: string;
  capacity: number;
  booked: number;
  available: number;
}

export interface Notification {
  id: number;
  event: string;
  channel: string;
  status: string;
  recipient_name?: string | null;
  phone?: string | null;
  telegram_chat_id?: string | null;
  license_plate?: string | null;
  message_text: string;
  action_url?: string | null;
  error_message?: string | null;
  created_at: string;
}

export interface ChatbotReply {
  reply: string;
  intent: string;
  metadata?: Record<string, unknown>;
}

export interface QuickIntakeInput {
  customer_name: string;
  phone: string;
  telegram_chat_id?: string | null;
  license_plate: string;
  vehicle_model: string;
  mechanic_id?: number | null;
  mileage?: number | null;
  notes?: string;
}

export interface QuoteInput {
  order_id: number;
  description: string;
  items: QuoteLineItem[];
  estimated_cost: number;
}

export interface QuoteDecisionInput {
  decision: 'aprobar' | 'rechazar';
  comment?: string;
}

export interface ReminderInput {
  vehicle_id: number;
  customer_id: number;
  component: string;
  condition_notes: string;
  due_date?: string;
  months_ahead?: number;
}

export interface AppointmentInput {
  appointment_date: string;
  time_slot: string;
  customer_name: string;
  phone: string;
  license_plate?: string;
  vehicle_model?: string;
  service_type: string;
  status?: AppointmentStatus;
  notes?: string;
}
