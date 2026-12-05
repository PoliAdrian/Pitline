import { useCallback, useEffect, useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { api } from '../api/client';
import type { Mechanic, MetricsSummary, Order, RepairStatus } from '../types/api';
import { money, REPAIR_STATUS_LABELS, timeOpen } from '../utils';
import { StatusBadge } from '../components/StatusBadge';
import { VehicleHistoryDrawer } from '../components/VehicleHistoryDrawer';
import { QuoteDrawer } from '../components/QuoteDrawer';
import { ReminderDrawer } from '../components/ReminderDrawer';

const STATUSES: RepairStatus[] = [
  'pendiente',
  'en_revision',
  'esperando_piezas',
  'completado',
  'entregado',
];

type ActiveDrawer =
  | { kind: 'history'; order: Order }
  | { kind: 'quote'; order: Order }
  | { kind: 'reminder'; order: Order };

export function WorkshopView({ notify }: { notify: (message: string) => void }) {
  const [metrics, setMetrics] = useState<MetricsSummary>({});
  const [mechanics, setMechanics] = useState<Mechanic[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [filter, setFilter] = useState<'todos' | RepairStatus>('todos');
  const [search, setSearch] = useState('');
  const [detail, setDetail] = useState(false);
  const [drawer, setDrawer] = useState<ActiveDrawer | null>(null);
  const [error, setError] = useState('');

  const reload = useCallback(async () => {
    try {
      const [m, me, o] = await Promise.all([
        api.metrics(),
        api.mechanics(),
        api.orders(),
      ]);
      setMetrics(m);
      setMechanics(me);
      setOrders(o);
      setError('');
    } catch {
      setError('No se pudieron cargar los datos del taller.');
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  const visible = useMemo(() => {
    const q = search.trim().toLowerCase();
    return orders.filter((o) => {
      if (filter !== 'todos' && o.status !== filter) return false;
      if (!q) return true;
      return `${o.vehicle.license_plate} ${o.vehicle.model} ${o.customer.name}`
        .toLowerCase()
        .includes(q);
    });
  }, [orders, filter, search]);

  async function intake(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const formEl = e.currentTarget;
    const form = new FormData(formEl);
    const contactRaw = String(form.get('phone') ?? '').trim();
    const plateRaw = String(form.get('license_plate') ?? '').trim().toUpperCase();
    const mechanicRaw = String(form.get('mechanic_id') ?? '').trim();
    const mileageRaw = String(form.get('mileage') ?? '').trim();
    const notesRaw = String(form.get('notes') ?? '').trim();

    try {
      await api.quickIntake({
        customer_name: String(form.get('customer_name') ?? '').trim(),
        phone: contactRaw,
        license_plate: plateRaw,
        vehicle_model: String(form.get('vehicle_model') ?? '').trim(),
        ...(mechanicRaw ? { mechanic_id: Number(mechanicRaw) } : {}),
        ...(mileageRaw ? { mileage: Number(mileageRaw) } : {}),
        ...(notesRaw ? { notes: notesRaw } : {}),
      });
      formEl.reset();
      void reload();
      notify('Entrada registrada en cola');
    } catch {
      setError('No se pudo registrar la entrada.');
    }
  }

  async function changeStatus(order: Order, status: RepairStatus) {
    try {
      await api.updateOrderStatus(order.id, status);
      void reload();
      notify(
        status === 'entregado'
          ? 'Entregado · Aviso con reseña enviado'
          : 'Estado actualizado · Aviso registrado',
      );
    } catch {
      setError('No se pudo actualizar el estado.');
    }
  }

  async function changeMechanic(order: Order, value: string) {
    try {
      await api.updateOrder(order.id, {
        mechanic_id: value ? Number(value) : null,
      });
      void reload();
    } catch {
      setError('No se pudo asignar el mecánico.');
    }
  }

  const byStatus = metrics.active_vehicles_by_status ?? {};
  const inWorkshop =
    metrics.active_total ??
    orders.filter((o) => o.status !== 'entregado').length;
  const waitingParts =
    byStatus.esperando_piezas ??
    orders.filter((o) => o.status === 'esperando_piezas').length;
  const readyCount =
    byStatus.completado ??
    orders.filter((o) => o.status === 'completado').length;

  const mechanicLoadText =
    metrics.workload_per_mechanic?.length
      ? metrics.workload_per_mechanic
          .map((m) => `${m.name.split(' ')[0]} · ${m.workload}`)
          .join('   ')
      : mechanics
          .map(
            (m) =>
              `${m.name.split(' ')[0]} · ${
                m.active_workload ??
                orders.filter(
                  (o) =>
                    o.mechanic_id === m.id &&
                    o.status !== 'entregado' &&
                    o.status !== 'completado',
                ).length
              }`,
          )
          .join('   ');

  return (
    <>
      <div className="metrics-strip">
        <div className="metrics-strip-inner">
          {[
            ['En taller', inWorkshop],
            ['Esperando piezas', waitingParts],
            ['Listos', readyCount],
            ['Est. mes', money(metrics.estimated_monthly_revenue ?? 0)],
          ].map(([label, value]) => (
            <div className="metric" key={String(label)}>
              <span>{label}</span>
              <strong className="numeric">{value}</strong>
            </div>
          ))}
          <div className="mechanic-load">
            <span>Carga</span>
            <strong className="numeric">{mechanicLoadText || 'Sin asignaciones'}</strong>
          </div>
        </div>
      </div>

      <main className="page">
        <div className="page-heading">
          <h1>Cola del taller</h1>
        </div>

        <form className="intake" onSubmit={intake}>
          <label className="field">
            Cliente
            <input name="customer_name" required placeholder="Laura Gómez" />
          </label>
          <label className="field">
            Teléfono / Telegram
            <input name="phone" required placeholder="612 345 678" />
          </label>
          <label className="field">
            Matrícula
            <input
              className="mono plate-input"
              name="license_plate"
              required
              placeholder="4821-KLM"
            />
          </label>
          <label className="field">
            Modelo
            <input name="vehicle_model" required placeholder="Seat León 1.5 TSI" />
          </label>

          {detail && (
            <>
              <label className="field">
                Mecánico
                <select name="mechanic_id">
                  <option value="">Sin asignar</option>
                  {mechanics.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name}
                    </option>
                  ))}
                </select>
              </label>
              <label className="field">
                Km actuales
                <input name="mileage" type="number" min="0" placeholder="84500" />
              </label>
              <label className="field wide">
                Nota inicial
                <input name="notes" placeholder="Ruido al frenar" />
              </label>
            </>
          )}

          <div className="intake-actions">
            <button
              className="text-button"
              type="button"
              onClick={() => setDetail(!detail)}
            >
              {detail ? '− Detalles' : '+ Detalles'}
            </button>
            <button className="button primary">Registrar entrada</button>
          </div>
        </form>

        <div className="list-toolbar">
          <div className="tabs">
            {(['todos', ...STATUSES] as const).map((s) => (
              <button
                key={s}
                type="button"
                onClick={() => setFilter(s)}
                className={filter === s ? 'selected' : ''}
              >
                {s === 'todos' ? 'Todos' : <StatusBadge status={s} />}
                <span className="numeric">
                  {s === 'todos'
                    ? orders.length
                    : orders.filter((o) => o.status === s).length}
                </span>
              </button>
            ))}
          </div>

          <label className="search-box">
            <Search size={16} />
            <input
              aria-label="Buscar matrícula o cliente"
              placeholder="Buscar matrícula o cliente"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
        </div>

        {error && <p className="error">{error}</p>}

        <section className="queue-list">
          {visible.map((order) => (
            <article className="queue-row" key={order.id}>
              <div className="plate mono">{order.vehicle.license_plate}</div>
              <div className="vehicle-cell">
                <strong>{order.vehicle.model}</strong>
                <span>{order.customer.name}</span>
              </div>
              <label className="inline-select">
                <span className="sr-only">Estado</span>
                <select
                  value={order.status}
                  onChange={(e) =>
                    void changeStatus(order, e.target.value as RepairStatus)
                  }
                >
                  {STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {REPAIR_STATUS_LABELS[s]}
                    </option>
                  ))}
                </select>
              </label>
              <select
                aria-label="Mecánico"
                className="plain-select"
                value={order.mechanic_id ?? ''}
                onChange={(e) => void changeMechanic(order, e.target.value)}
              >
                <option value="">Sin asignar</option>
                {mechanics.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </select>
              <time className="numeric open-time">{timeOpen(order.opened_at)}</time>
              <div className="row-actions">
                <button
                  type="button"
                  className="text-button"
                  onClick={() => setDrawer({ kind: 'history', order })}
                >
                  Historial
                </button>
                <button
                  type="button"
                  className="text-button"
                  onClick={() => setDrawer({ kind: 'quote', order })}
                >
                  Presupuesto
                </button>
                <button
                  type="button"
                  className="text-button"
                  onClick={() => setDrawer({ kind: 'reminder', order })}
                >
                  Alerta
                </button>
              </div>
            </article>
          ))}
          {!visible.length && <p className="empty">Sin vehículos en cola</p>}
        </section>
      </main>

      {drawer?.kind === 'history' && (
        <VehicleHistoryDrawer
          vehicle={drawer.order.vehicle}
          onClose={() => setDrawer(null)}
        />
      )}
      {drawer?.kind === 'quote' && (
        <QuoteDrawer
          order={drawer.order}
          onClose={() => setDrawer(null)}
          onCreated={() => notify('Presupuesto creado y enlace generado')}
        />
      )}
      {drawer?.kind === 'reminder' && (
        <ReminderDrawer
          vehicle={drawer.order.vehicle}
          customerId={drawer.order.customer_id}
          onClose={() => setDrawer(null)}
          onCreated={() => notify('Alerta preventiva programada')}
        />
      )}
    </>
  );
}
