import { useEffect, type ReactNode } from 'react';
import { X } from 'lucide-react';
export function Drawer({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  useEffect(() => { const key = (event: KeyboardEvent) => { if (event.key === 'Escape') onClose(); }; window.addEventListener('keydown', key); return () => window.removeEventListener('keydown', key); }, [onClose]);
  return <><button className="drawer-scrim" aria-label="Cerrar panel" onClick={onClose}/><aside className="drawer"><header className="drawer-head"><h2>{title}</h2><button className="icon-button" onClick={onClose} aria-label="Cerrar"><X size={18}/></button></header><div className="drawer-body">{children}</div></aside></>;
}
