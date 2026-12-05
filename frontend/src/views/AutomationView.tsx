import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client';
import type { Notification } from '../types/api';
import { timeLabel } from '../utils';
import { StatusBadge } from '../components/StatusBadge';

const QUICK_CHIPS = [
  'Precio cambio de aceite',
  'Horario del taller',
  'Estado 4821-KLM',
];

export function AutomationView({ notify }: { notify: (message: string) => void }) {
  const [rows, setRows] = useState<Notification[]>([]);
  const [chat, setChat] = useState<Array<{ from: string; text: string }>>([]);
  const [input, setInput] = useState('');
  const [error, setError] = useState('');

  const reload = useCallback(() => {
    api
      .notifications()
      .then((list) => {
        setRows(list);
        setError('');
      })
      .catch(() => setError('No se pudieron cargar los avisos.'));
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  async function send(text = input) {
    const trimmed = text.trim();
    if (!trimmed) return;
    setChat((c) => [...c, { from: 'Cliente', text: trimmed }]);
    setInput('');
    try {
      const response = await api.chatbotMessage(trimmed);
      setChat((c) => [...c, { from: 'Chatbot', text: response.reply }]);
    } catch {
      setChat((c) => [
        ...c,
        { from: 'Chatbot', text: 'El servicio no está disponible.' },
      ]);
    }
  }

  async function testWebhook() {
    try {
      const result = await api.testN8n();
      notify(
        result.status === 'enviado'
          ? 'Webhook n8n enviado'
          : 'Webhook registrado en modo sandbox',
      );
      reload();
    } catch {
      setError('No se pudo probar el webhook.');
    }
  }

  return (
    <main className="page">
      <div className="page-heading">
        <h1>Automatización</h1>
      </div>

      <div className="automation-grid">
        <section className="chat-section">
          <h2>Simulador de chatbot</h2>
          <div className="quick-chips">
            {QUICK_CHIPS.map((chip) => (
              <button
                type="button"
                className="chip"
                key={chip}
                onClick={() => void send(chip)}
              >
                {chip}
              </button>
            ))}
          </div>

          <div className="chat-thread">
            {chat.length === 0 && (
              <p className="muted">Prueba una consulta rápida o escribe un mensaje.</p>
            )}
            {chat.map((m, i) => (
              <p key={i}>
                <strong>{m.from}</strong>
                <span>{m.text}</span>
              </p>
            ))}
          </div>

          <form
            className="chat-input"
            onSubmit={(e) => {
              e.preventDefault();
              void send();
            }}
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              aria-label="Mensaje"
              placeholder="Estado 4821-KLM"
            />
            <button className="button primary">Enviar</button>
          </form>
        </section>

        <section className="webhook-section">
          <div className="section-heading">
            <h2>Registro de webhooks</h2>
            <button
              type="button"
              className="button secondary"
              onClick={() => void testWebhook()}
            >
              Probar webhook n8n
            </button>
          </div>

          {error && <p className="error">{error}</p>}

          <div className="table-head webhook-row">
            <span>Hora</span>
            <span>Evento</span>
            <span>Destinatario</span>
            <span>Estado</span>
          </div>

          <div className="flat-list">
            {rows.map((n) => (
              <article className="webhook-row flat-row" key={n.id}>
                <span className="numeric">{timeLabel(n.created_at)}</span>
                <span className="mono">{n.event}</span>
                <span>
                  {n.recipient_name || n.phone || n.license_plate || 'Sistema'}
                </span>
                <StatusBadge status={n.status} />
              </article>
            ))}
            {rows.length === 0 && <p className="empty">Sin eventos registrados</p>}
          </div>
        </section>
      </div>
    </main>
  );
}
