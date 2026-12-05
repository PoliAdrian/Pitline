import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Reminder, Vehicle } from '../types/api';
import { componentLabel, dateLabel } from '../utils';
import { StatusBadge } from '../components/StatusBadge';
import { ReminderDrawer } from '../components/ReminderDrawer';

export function PreventiveView({ notify }: { notify?: (message: string) => void }) {
  const [rows, setRows] = useState<Reminder[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [error, setError] = useState('');

  const reload = useCallback(() => {
    Promise.all([api.reminders(), api.vehicles()])
      .then(([r, v]) => {
        setRows(r);
        setVehicles(v);
        setError('');
      })
      .catch(() => setError('No se pudieron cargar los avisos.'));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  async function dispatch() {
    try {
      const result = await api.dispatchDueReminders();
      notify?.(`${result.dispatched ?? 0} avisos vencidos despachados`);
      reload();
    } catch {
      setError('No se pudieron ejecutar los avisos.');
    }
  }

  return (
    <main className="page">
      <div className="page-heading">
        <h1>Preventivo</h1>
        <div className="heading-actions">
          <button
            type="button"
            className="button secondary"
            onClick={() => void dispatch()}
          >
            Ejecutar avisos vencidos
          </button>
          <button
            type="button"
            className="button primary"
            disabled={!vehicles.length}
            onClick={() => setDrawerOpen(true)}
          >
            Nueva alerta
          </button>
        </div>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="table-head reminder-row">
        <span>Componente</span>
        <span>Vehículo</span>
        <span>Cliente</span>
        <span>Nota técnica</span>
        <span>Fecha aviso</span>
        <span>Estado</span>
      </div>

      <section className="flat-list">
        {rows.map((r) => {
          const vehicle =
            r.vehicle ?? vehicles.find((x) => x.id === r.vehicle_id);
          const badgeStatus = r.status === 'pendiente' ? 'programado' : r.status;
          return (
            <article className="reminder-row flat-row" key={r.id}>
              <strong>{componentLabel(r.component)}</strong>
              <span className="mono">
                {vehicle ? `${vehicle.license_plate} · ${vehicle.model}` : '—'}
              </span>
              <span>{r.customer?.name ?? '—'}</span>
              <span>{r.condition_notes || '—'}</span>
              <span className="numeric">{dateLabel(r.due_date)}</span>
              <StatusBadge status={badgeStatus} />
            </article>
          );
        })}
        {!rows.length && <p className="empty">Sin alertas preventivas</p>}
      </section>

      {drawerOpen && vehicles.length > 0 && (
        <ReminderDrawer
          vehicles={vehicles}
          onClose={() => setDrawerOpen(false)}
          onCreated={() => {
            reload();
            notify?.('Alerta preventiva programada');
          }}
        />
      )}
    </main>
  );
}
