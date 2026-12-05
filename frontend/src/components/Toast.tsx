import { useEffect } from 'react';
export function Toast({ message, onClose }: { message: string; onClose: () => void }) { useEffect(() => { const id = window.setTimeout(onClose, 3600); return () => window.clearTimeout(id); }, [onClose]); return <div className="toast" role="status">{message}</div>; }
