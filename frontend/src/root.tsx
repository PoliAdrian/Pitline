import { useCallback, useEffect, useState } from 'react';
import { TopBar } from './components/TopBar';
import { Toast } from './components/Toast';
import { useTheme } from './hooks/useTheme';
import { APP_NAME } from './config/brand';
import { WorkshopView } from './views/WorkshopView';
import { AppointmentsView } from './views/AppointmentsView';
import { CustomersView } from './views/CustomersView';
import { QuotesView } from './views/QuotesView';
import { PreventiveView } from './views/PreventiveView';
import { AutomationView } from './views/AutomationView';
import { PublicQuoteView } from './views/PublicQuoteView';

export function App() {
  const [path, setPath] = useState(location.pathname);
  const [toast, setToast] = useState('');
  const { theme, toggleTheme } = useTheme();
  const navigate = useCallback(() => setPath(location.pathname), []);
  const notify = useCallback((message: string) => setToast(message), []);

  useEffect(() => {
    const onPop = () => navigate();
    window.addEventListener('popstate', onPop);
    const onClick = (event: MouseEvent) => {
      const target = event.target as HTMLElement;
      const link = target.closest('a');
      if (link && link.origin === location.origin && !link.target) {
        event.preventDefault();
        history.pushState({}, '', link.href);
        navigate();
      }
    };
    document.addEventListener('click', onClick);
    return () => {
      window.removeEventListener('popstate', onPop);
      document.removeEventListener('click', onClick);
    };
  }, [navigate]);

  useEffect(() => {
    document.title = `${APP_NAME} · Gestión de taller`;
  }, []);

  const match = path.match(/^\/aprobar\/([^/]+)$/);
  if (match) {
    return (
      <>
        <PublicQuoteView
          token={decodeURIComponent(match[1])}
          theme={theme}
          onToggleTheme={toggleTheme}
        />
        {toast && <Toast message={toast} onClose={() => setToast('')} />}
      </>
    );
  }

  const page =
    path === '/citas' ? (
      <AppointmentsView />
    ) : path === '/clientes' ? (
      <CustomersView />
    ) : path === '/presupuestos' ? (
      <QuotesView notify={notify} />
    ) : path === '/preventivo' ? (
      <PreventiveView notify={notify} />
    ) : path === '/automatizacion' ? (
      <AutomationView notify={notify} />
    ) : (
      <WorkshopView notify={notify} />
    );

  return (
    <>
      <TopBar path={path} theme={theme} onToggleTheme={toggleTheme} />
      {page}
      {toast && <Toast message={toast} onClose={() => setToast('')} />}
    </>
  );
}
