import { useCallback, useEffect, useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { api } from '../api/client';
import type { Customer, Order, Vehicle } from '../types/api';
import { VehicleHistoryDrawer } from '../components/VehicleHistoryDrawer';

export function CustomersView() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [search, setSearch] = useState('');
  const [selectedVehicle, setSelectedVehicle] = useState<Vehicle | null>(null);
  const [error, setError] = useState('');

  const reload = useCallback(() => {
    Promise.all([api.customers(), api.vehicles(), api.orders()])
      .then(([c, v, o]) => {
        setCustomers(c);
        setVehicles(v);
        setOrders(o);
        setError('');
      })
      .catch(() => setError('No se pudo cargar el directorio.'));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  const rows = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return customers;
    return customers.filter((c) => {
      const fleetPlates = vehicles
        .filter((v) => v.customer_id === c.id)
        .map((v) => `${v.license_plate} ${v.model}`)
        .join(' ');
      return `${c.name} ${c.phone} ${fleetPlates}`.toLowerCase().includes(q);
    });
  }, [customers, vehicles, search]);

  return (
    <main className="page">
      <div className="page-heading">
        <h1>Clientes</h1>
        <label className="search-box">
          <Search size={16} />
          <input
            aria-label="Buscar clientes"
            placeholder="Nombre, teléfono o matrícula"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="table-head customer-row">
        <span>Cliente</span>
        <span>Contacto</span>
        <span>Vehículos</span>
        <span>Visitas</span>
        <span />
      </div>

      <section className="flat-list">
        {rows.map((c) => {
          const fleet = vehicles.filter((v) => v.customer_id === c.id);
          const visits = orders.filter((o) => o.customer_id === c.id).length;
          return (
            <article className="customer-row flat-row" key={c.id}>
              <strong>{c.name}</strong>
              <span>
                <span className="numeric">{c.phone || '—'}</span>{' '}
                {c.telegram_chat_id && <span className="subtle-tag">Telegram</span>}
              </span>
              <div className="vehicle-links">
                {fleet.map((v) => (
                  <button
                    type="button"
                    className="plate-link mono"
                    key={v.id}
                    onClick={() => setSelectedVehicle(v)}
                  >
                    {v.license_plate}
                  </button>
                ))}
              </div>
              <span className="numeric">{visits}</span>
              <button
                type="button"
                className="text-button"
                disabled={!fleet[0]}
                onClick={() => fleet[0] && setSelectedVehicle(fleet[0])}
              >
                Ver historial
              </button>
            </article>
          );
        })}
        {rows.length === 0 && <p className="empty">Sin clientes registrados</p>}
      </section>

      {selectedVehicle && (
        <VehicleHistoryDrawer
          vehicle={selectedVehicle}
          onClose={() => setSelectedVehicle(null)}
        />
      )}
    </main>
  );
}
