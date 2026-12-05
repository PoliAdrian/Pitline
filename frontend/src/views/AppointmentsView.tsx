import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Appointment, AppointmentCapacity, AppointmentStatus } from '../types/api';
import { APPOINTMENT_STATUS_LABELS } from '../utils';

const APPOINTMENT_STATUSES: AppointmentStatus[] = [
  'solicitada',
  'confirmada',
  'en_taller',
  'cancelada',
];

export function AppointmentsView() {
  const today = new Date().toISOString().slice(0, 10);
  const [date, setDate] = useState(today);
  const [rows, setRows] = useState<Appointment[]>([]);
  const [capacity, setCapacity] = useState<AppointmentCapacity | null>(null);
  const [error, setError] = useState('');

  const reload = useCallback(async () => {
    try {
      const [list, cap] = await Promise.all([
        api.appointments(date),
        api.appointmentCapacity(date),
      ]);
      setRows(list.sort((a, b) => a.time_slot.localeCompare(b.time_slot)));
      setCapacity(cap);
      setError('');
    } catch {
      setError('No se pudieron cargar las citas.');
    }
  }, [date]);

  useEffect(() => {
    void reload();
  }, [reload]);

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const formEl = e.currentTarget;
    const f = new FormData(formEl);
    const vehicleRaw = String(f.get('vehicle') ?? '').trim();
    const [plate, ...modelParts] = vehicleRaw.split(/[·,]/);

    try {
      await api.createAppointment({
        appointment_date: String(f.get('appointment_date')),
        time_slot: String(f.get('time_slot')),
        customer_name: String(f.get('customer_name')).trim(),
        phone: String(f.get('phone')).trim(),
        license_plate: plate ? plate.trim().toUpperCase() : undefined,
        vehicle_model: modelParts.join(' ').trim() || undefined,
        service_type: String(f.get('service_type')).trim(),
      });
      formEl.reset();
      void reload();
    } catch {
      setError('No se pudo agendar la cita.');
    }
  }

  return (
    <main className="page">
      <div className="page-heading">
        <h1>Agenda de citas</h1>
        <div className="heading-actions">
          <label className="field compact-field">
            Fecha
            <input
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
            />
          </label>
          <span className="capacity numeric">
            {capacity ? `${capacity.booked} / ${capacity.capacity} plazas` : `${rows.length} / 8 plazas`}
          </span>
        </div>
      </div>

      <form className="quick-form appointment-form" onSubmit={submit}>
        <label className="field">
          Fecha
          <input name="appointment_date" type="date" required defaultValue={date} />
        </label>
        <label className="field">
          Hora
          <input name="time_slot" type="time" required defaultValue="09:00" />
        </label>
        <label className="field">
          Cliente
          <input name="customer_name" required placeholder="Laura Gómez" />
        </label>
        <label className="field">
          Teléfono
          <input name="phone" required placeholder="612 345 678" />
        </label>
        <label className="field">
          Matrícula / Modelo
          <input name="vehicle" required placeholder="4821-KLM · Seat León" />
        </label>
        <label className="field">
          Servicio
          <input name="service_type" required placeholder="Cambio de aceite" />
        </label>
        <button className="button primary">Agendar cita</button>
      </form>

      {error && <p className="error">{error}</p>}

      <div className="table-head appointment-row">
        <span>Hora</span>
        <span>Cliente</span>
        <span>Vehículo</span>
        <span>Servicio</span>
        <span>Estado</span>
      </div>

      <section className="flat-list">
        {rows.map((row) => (
          <article className="appointment-row flat-row" key={row.id}>
            <strong className="numeric">{row.time_slot}</strong>
            <span>{row.customer_name}</span>
            <span className="mono">
              {[row.license_plate, row.vehicle_model].filter(Boolean).join(' · ') || '—'}
            </span>
            <span>{row.service_type}</span>
            <select
              aria-label="Estado"
              className="plain-select"
              value={row.status}
              onChange={(e) =>
                void api
                  .updateAppointment(row.id, {
                    status: e.target.value as AppointmentStatus,
                  })
                  .then(reload)
              }
            >
              {APPOINTMENT_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {APPOINTMENT_STATUS_LABELS[s]}
                </option>
              ))}
            </select>
          </article>
        ))}
        {rows.length === 0 && <p className="empty">Sin citas para esta fecha</p>}
      </section>
    </main>
  );
}
