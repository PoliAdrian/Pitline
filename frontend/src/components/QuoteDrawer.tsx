import { useState } from 'react';
import { Check, Copy, Plus, Trash2 } from 'lucide-react';
import { api } from '../api/client';
import type { Order } from '../types/api';
import { money } from '../utils';
import { Drawer } from './Drawer';

interface QuoteDraftLine {
  concept: string;
  amount: number;
}

export function QuoteDrawer({
  order,
  orders,
  onClose,
  onCreated,
}: {
  order?: Order;
  orders?: Order[];
  onClose: () => void;
  onCreated?: () => void;
}) {
  const [selectedOrderId, setSelectedOrderId] = useState<number>(
    order?.id ?? orders?.[0]?.id ?? 0,
  );
  const [description, setDescription] = useState('');
  const [lines, setLines] = useState<QuoteDraftLine[]>([{ concept: '', amount: 0 }]);
  const [createdUrl, setCreatedUrl] = useState('');
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState('');

  const activeOrder = order ?? orders?.find((item) => item.id === selectedOrderId);
  const total = lines.reduce((sum, line) => sum + (Number(line.amount) || 0), 0);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedOrderId) {
      setError('Selecciona una orden de taller.');
      return;
    }
    const validLines = lines.filter((line) => line.concept.trim());
    if (!validLines.length) {
      setError('Añade al menos una partida.');
      return;
    }
    setError('');
    try {
      const quote = await api.createQuote({
        order_id: selectedOrderId,
        description: description.trim() || validLines.map((l) => l.concept.trim()).join(', '),
        items: validLines.map((l) => ({
          concept: l.concept.trim(),
          quantity: 1,
          unit_price: Number(l.amount) || 0,
          subtotal: Number(l.amount) || 0,
        })),
        estimated_cost: total,
      });
      setCreatedUrl(`${location.origin}/aprobar/${quote.token}`);
      onCreated?.();
    } catch {
      setError('No se pudo crear el presupuesto.');
    }
  }

  function copyLink() {
    if (!createdUrl) return;
    void navigator.clipboard.writeText(createdUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  }

  return (
    <Drawer title="Nuevo presupuesto" onClose={onClose}>
      <form onSubmit={submit} className="form-stack">
        {order ? (
          <p className="muted mono">
            {order.vehicle.license_plate} · {order.vehicle.model}
          </p>
        ) : (
          <label className="field">
            Orden de taller
            <select
              required
              value={selectedOrderId}
              onChange={(e) => setSelectedOrderId(Number(e.target.value))}
            >
              {(orders ?? []).map((item) => (
                <option key={item.id} value={item.id}>
                  {item.vehicle.license_plate} · {item.vehicle.model} ({item.customer.name})
                </option>
              ))}
            </select>
          </label>
        )}

        {activeOrder && !order && (
          <p className="muted">Cliente: {activeOrder.customer.name}</p>
        )}

        <label className="field">
          Resumen
          <input
            required
            placeholder="Cambio de pastillas delanteras"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </label>

        {lines.map((line, index) => (
          <div className="line-item" key={index}>
            <label className="field">
              Concepto
              <input
                required
                placeholder="Juego pastillas"
                value={line.concept}
                onChange={(e) =>
                  setLines(
                    lines.map((item, i) =>
                      i === index ? { ...item, concept: e.target.value } : item,
                    ),
                  )
                }
              />
            </label>
            <label className="field">
              Importe (€)
              <input
                required
                type="number"
                min="0"
                step="0.01"
                className="numeric"
                value={line.amount}
                onChange={(e) =>
                  setLines(
                    lines.map((item, i) =>
                      i === index ? { ...item, amount: Number(e.target.value) } : item,
                    ),
                  )
                }
              />
            </label>
            {lines.length > 1 && (
              <button
                type="button"
                className="icon-button"
                aria-label="Eliminar partida"
                onClick={() => setLines(lines.filter((_, i) => i !== index))}
              >
                <Trash2 size={16} />
              </button>
            )}
          </div>
        ))}

        <button
          type="button"
          className="text-button"
          onClick={() => setLines([...lines, { concept: '', amount: 0 }])}
        >
          <Plus size={15} /> Añadir partida
        </button>

        <div className="total-row">
          <strong>Total</strong>
          <strong className="numeric">{money(total)}</strong>
        </div>

        {error && <p className="error">{error}</p>}

        {createdUrl ? (
          <div className="copy-link">
            <input readOnly value={createdUrl} className="mono" />
            <button
              type="button"
              className="icon-button"
              aria-label="Copiar enlace"
              onClick={copyLink}
            >
              {copied ? <Check size={16} /> : <Copy size={16} />}
            </button>
          </div>
        ) : (
          <button className="button primary">Enviar presupuesto</button>
        )}
      </form>
    </Drawer>
  );
}
