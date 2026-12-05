import { useState } from 'react';
import { api } from '../api/client';
import type { Vehicle } from '../types/api';
import { COMPONENT_OPTIONS } from '../utils';
import { Drawer } from './Drawer';

export function ReminderDrawer({
  vehicle,
  customerId,
  vehicles,
  onClose,
  onCreated,
}: {
  vehicle?: { id: number; license_plate: string; model: string; customer_id?: number };
  customerId?: number;
  vehicles?: Vehicle[];
  onClose: () => void;
  onCreated?: () => void;
}) {
  const [selectedVehicleId, setSelectedVehicleId] = useState<number>(
    vehicle?.id ?? vehicles?.[0]?.id ?? 0,
  );
  const [component, setComponent] = useState('pastillas_freno');
  const [note, setNote] = useState('');
  const [dueDate, setDueDate] = useState(() => {
    const d = new Date();
    d.setMonth(d.getMonth() + 6);
    return d.toISOString().slice(0, 10);
  });
  const [error, setError] = useState('');

  const activeVehicle =
    vehicle ?? vehicles?.find((item) => item.id === selectedVehicleId);
  const resolvedCustomerId = customerId ?? activeVehicle?.customer_id;

  function offset(months: number) {
    const d = new Date();
    d.setMonth(d.getMonth() + months);
    setDueDate(d.toISOString().slice(0, 10));
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedVehicleId || !resolvedCustomerId) {
      setError('Selecciona un vehículo válido.');
      return;
    }
    setError('');
    try {
      await api.createReminder({
        vehicle_id: selectedVehicleId,
        customer_id: resolvedCustomerId,
        component,
        condition_notes: note.trim(),
        due_date: dueDate,
      });
      onCreated?.();
      onClose();
    } catch {
      setError('No se pudo programar el aviso.');
    }
  }

  return (
    <Drawer title="Nueva alerta" onClose={onClose}>
      <form onSubmit={submit} className="form-stack">
        {vehicle ? (
          <p className="muted mono">
            {vehicle.license_plate} · {vehicle.model}
          </p>
        ) : (
          <label className="field">
            Vehículo
            <select
              required
              value={selectedVehicleId}
              onChange={(e) => setSelectedVehicleId(Number(e.target.value))}
            >
              {(vehicles ?? []).map((item) => (
                <option key={item.id} value={item.id}>
                  {item.license_plate} · {item.model}
                </option>
              ))}
            </select>
          </label>
        )}

        <label className="field">
          Componente
          <select value={component} onChange={(e) => setComponent(e.target.value)}>
            {COMPONENT_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          Nota de desgaste
          <textarea
            rows={2}
            placeholder="Pastillas al 25%, revisar en 6 meses"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
        </label>

        <label className="field">
          Fecha del aviso
          <input
            required
            type="date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
          />
        </label>

        <div className="quick-dates">
          <button type="button" className="text-button" onClick={() => offset(6)}>
            +6 meses
          </button>
          <button type="button" className="text-button" onClick={() => offset(12)}>
            +12 meses
          </button>
        </div>

        {error && <p className="error">{error}</p>}
        <button className="button primary">Programar aviso</button>
      </form>
    </Drawer>
  );
}
