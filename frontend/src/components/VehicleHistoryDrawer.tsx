import { useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Order } from '../types/api';
import { dateLabel, money } from '../utils';
import { Drawer } from './Drawer';
import { StatusBadge } from './StatusBadge';

export interface VehicleRef {
  id: number;
  license_plate: string;
  model: string;
  customer_id?: number;
}

export function VehicleHistoryDrawer({
  vehicle,
  onClose,
}: {
  vehicle: VehicleRef;
  onClose: () => void;
}) {
  const [items, setItems] = useState<Order[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .vehicleHistory(vehicle.id)
      .then(setItems)
      .catch(() => setError('No se pudo cargar el historial.'));
  }, [vehicle.id]);

  return (
    <Drawer title={`${vehicle.license_plate} · ${vehicle.model}`} onClose={onClose}>
      {error && <p className="error">{error}</p>}
      {items.map((item) => (
        <article className="history-row" key={item.id}>
          <div className="history-head">
            <strong className="numeric">{dateLabel(item.opened_at)}</strong>
            <StatusBadge status={item.status} />
          </div>
          <div className="history-meta">
            {item.mileage != null && (
              <span className="mono numeric">{item.mileage.toLocaleString('es-ES')} km</span>
            )}
            {item.mechanic?.name && <span>{item.mechanic.name}</span>}
            {item.estimated_total > 0 && (
              <strong className="numeric">{money(item.estimated_total)}</strong>
            )}
          </div>
          {item.parts_replaced?.length > 0 && (
            <p className="history-parts">Piezas: {item.parts_replaced.join(', ')}</p>
          )}
          {item.notes && <p>{item.notes}</p>}
        </article>
      ))}
      {!items.length && !error && <p className="muted">Sin intervenciones registradas</p>}
    </Drawer>
  );
}
