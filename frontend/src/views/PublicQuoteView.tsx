import { useEffect, useState } from 'react';
import { Moon, Sun } from 'lucide-react';
import { api } from '../api/client';
import type { PublicQuote } from '../types/api';
import { APP_NAME } from '../config/brand';
import type { Theme } from '../hooks/useTheme';
import { money, quoteItemAmount, quoteItemLabel } from '../utils';
import { BrandMark } from '../components/BrandMark';
import { StatusBadge } from '../components/StatusBadge';

export function PublicQuoteView({
  token,
  theme,
  onToggleTheme,
}: {
  token: string;
  theme: Theme;
  onToggleTheme: () => void;
}) {
  const [quote, setQuote] = useState<PublicQuote | null>(null);
  const [comment, setComment] = useState('');
  const [doneStatus, setDoneStatus] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .publicQuote(token)
      .then((q) => {
        setQuote(q);
        setError('');
      })
      .catch(() => setError('No se encontró el presupuesto.'));
  }, [token]);

  async function decide(decision: 'aprobar' | 'rechazar') {
    setSubmitting(true);
    setError('');
    try {
      const updated = await api.decideQuote(token, {
        decision,
        comment: comment.trim() || undefined,
      });
      setQuote((prev) => (prev ? { ...prev, status: updated.status } : prev));
      setDoneStatus(updated.status);
    } catch {
      setError('No se pudo guardar la respuesta.');
    } finally {
      setSubmitting(false);
    }
  }

  const brandName = quote?.app_name || APP_NAME;
  const finalStatus = doneStatus || (quote && quote.status !== 'pendiente' ? quote.status : '');

  return (
    <>
      <header className="public-bar">
        <a className="brand" href="/">
          <BrandMark />
          <span>{brandName}</span>
        </a>
        <button
          type="button"
          className="icon-button theme-toggle"
          onClick={onToggleTheme}
          aria-label="Cambiar tema"
        >
          {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
        </button>
      </header>

      <main className="public-quote">
        <h1>Presupuesto de reparación</h1>
        {error && <p className="error">{error}</p>}
        {quote && (
          <>
            <p className="public-vehicle">
              <span className="mono">{quote.vehicle.license_plate}</span> ·{' '}
              {quote.vehicle.model}
            </p>
            {quote.description && <p className="muted">{quote.description}</p>}

            <section className="breakdown">
              {(quote.items ?? []).map((line, i) => (
                <div className="breakdown-row" key={i}>
                  <span>{quoteItemLabel(line)}</span>
                  <span className="numeric">{money(quoteItemAmount(line))}</span>
                </div>
              ))}
              <div className="breakdown-total">
                <strong>Total</strong>
                <strong className="numeric">{money(quote.estimated_cost)}</strong>
              </div>
            </section>

            {finalStatus ? (
              <div className="final-state">
                <StatusBadge status={finalStatus} />
                <p>Respuesta registrada. Gracias por confirmar.</p>
              </div>
            ) : (
              <>
                <label className="field public-comment">
                  Comentario opcional
                  <input
                    type="text"
                    placeholder="Llamar antes de cambiar piezas extra"
                    value={comment}
                    onChange={(e) => setComment(e.target.value)}
                  />
                </label>
                <div className="decision-actions">
                  <button
                    type="button"
                    disabled={submitting}
                    className="button primary"
                    onClick={() => void decide('aprobar')}
                  >
                    Aprobar presupuesto
                  </button>
                  <button
                    type="button"
                    disabled={submitting}
                    className="button secondary"
                    onClick={() => void decide('rechazar')}
                  >
                    Rechazar
                  </button>
                </div>
              </>
            )}
          </>
        )}
      </main>
    </>
  );
}
