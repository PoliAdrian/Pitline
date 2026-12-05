import { useCallback, useEffect, useState } from 'react';
import { Copy, ExternalLink } from 'lucide-react';
import { api } from '../api/client';
import type { Order, Quote, QuoteStatus } from '../types/api';
import { money } from '../utils';
import { StatusBadge } from '../components/StatusBadge';
import { QuoteDrawer } from '../components/QuoteDrawer';

export function QuotesView({ notify }: { notify?: (message: string) => void }) {
  const [quotes, setQuotes] = useState<Quote[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [filter, setFilter] = useState<'todos' | QuoteStatus>('todos');
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [error, setError] = useState('');

  const reload = useCallback(() => {
    Promise.all([api.quotes(), api.orders()])
      .then(([q, o]) => {
        setQuotes(q);
        setOrders(o);
        setError('');
      })
      .catch(() => setError('No se pudieron cargar los presupuestos.'));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  const rows = quotes.filter((q) => filter === 'todos' || q.status === filter);

  function copyLink(token: string) {
    const link = `${location.origin}/aprobar/${token}`;
    void navigator.clipboard.writeText(link);
    notify?.('Enlace copiado');
  }

  return (
    <main className="page">
      <div className="page-heading">
        <h1>Presupuestos</h1>
        <button
          type="button"
          className="button primary"
          disabled={!orders.length}
          onClick={() => setDrawerOpen(true)}
        >
          Nuevo presupuesto
        </button>
      </div>

      <div className="tabs simple-tabs">
        {(['todos', 'pendiente', 'aprobado', 'rechazado'] as const).map((s) => (
          <button
            type="button"
            className={filter === s ? 'selected' : ''}
            key={s}
            onClick={() => setFilter(s)}
          >
            {s === 'todos' ? 'Todos' : <StatusBadge status={s} />}
          </button>
        ))}
      </div>

      {error && <p className="error">{error}</p>}

      <section className="flat-list">
        {rows.map((q) => (
          <article className="quote-row flat-row" key={q.id}>
            <div>
              <strong>
                <span className="mono">{q.vehicle.license_plate}</span> · {q.vehicle.model}
              </strong>
              <span>{q.customer.name}</span>
            </div>
            <span>{q.description || 'Reparación'}</span>
            <strong className="numeric amount">{money(q.estimated_cost)}</strong>
            <StatusBadge status={q.status} />
            <div className="row-actions">
              <button
                type="button"
                className="text-button"
                onClick={() => copyLink(q.token)}
              >
                <Copy size={14} /> Copiar enlace
              </button>
              <a
                className="text-button"
                href={`/aprobar/${q.token}`}
                target="_blank"
                rel="noreferrer"
              >
                <ExternalLink size={14} /> Abrir vista
              </a>
            </div>
          </article>
        ))}
        {!rows.length && <p className="empty">Sin presupuestos</p>}
      </section>

      {drawerOpen && orders.length > 0 && (
        <QuoteDrawer
          orders={orders}
          onClose={() => setDrawerOpen(false)}
          onCreated={() => {
            reload();
            notify?.('Presupuesto creado');
          }}
        />
      )}
    </main>
  );
}
