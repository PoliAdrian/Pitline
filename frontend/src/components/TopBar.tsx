import { Moon, Sun } from 'lucide-react';
import { APP_NAME } from '../config/brand';
import { BrandMark } from './BrandMark';
import type { Theme } from '../hooks/useTheme';
export const NAV = [['/taller','Taller'],['/citas','Citas'],['/clientes','Clientes'],['/presupuestos','Presupuestos'],['/preventivo','Preventivo'],['/automatizacion','Automatización']] as const;
export function TopBar({ path, theme, onToggleTheme }: { path: string; theme: Theme; onToggleTheme: () => void }) {
  return <header className="topbar"><a className="brand" href="/taller"><BrandMark/><span>{APP_NAME}</span></a><nav className="main-nav" aria-label="Navegación principal">{NAV.map(([href,label])=><a key={href} href={href} className={(path === '/' ? href === '/taller' : path === href) ? 'active' : ''}>{label}</a>)}</nav><button className="icon-button theme-toggle" onClick={onToggleTheme} aria-label={theme === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}>{theme === 'dark' ? <Sun size={16}/> : <Moon size={16}/>}</button></header>;
}
