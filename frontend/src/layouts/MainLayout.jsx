/**
 * MainLayout – sidebar navigation + top bar + content area.
 *
 * Uses React Router's <Outlet /> to render the active page.
 */
import { NavLink, Outlet } from 'react-router-dom';
import {
  HomeIcon,
  CubeIcon,
  UsersIcon,
  ClipboardDocumentListIcon,
} from '@heroicons/react/24/outline';

const navItems = [
  { to: '/', label: 'Dashboard', Icon: HomeIcon },
  { to: '/products', label: 'Products', Icon: CubeIcon },
  { to: '/customers', label: 'Customers', Icon: UsersIcon },
  { to: '/orders', label: 'Orders', Icon: ClipboardDocumentListIcon },
];

export default function MainLayout() {
  return (
    <div className="flex h-screen overflow-hidden">
      {/* ---- Sidebar ---- */}
      <aside className="hidden md:flex w-64 flex-col bg-surface-alt border-r border-border">
        {/* Brand */}
        <div className="flex items-center gap-3 px-6 py-5 border-b border-border">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
            <CubeIcon className="w-5 h-5 text-white" />
          </div>
          <span className="text-lg font-bold tracking-tight text-text-primary">
            InvenTrack
          </span>
        </div>

        {/* Nav links */}
        <nav className="flex-1 px-3 py-4 space-y-1">
          {navItems.map(({ to, label, Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-primary-600/20 text-primary-400'
                    : 'text-text-secondary hover:bg-surface-hover hover:text-text-primary'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-border">
          <p className="text-xs text-text-muted">
            © 2026 InvenTrack v1.0
          </p>
        </div>
      </aside>

      {/* ---- Main content ---- */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top bar (mobile nav + header) */}
        <header className="flex items-center justify-between px-6 py-4 border-b border-border bg-surface-alt/60 backdrop-blur-xl">
          {/* Mobile nav */}
          <div className="flex md:hidden items-center gap-3">
            {navItems.map(({ to, label, Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `p-2 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary-600/20 text-primary-400'
                      : 'text-text-secondary hover:text-text-primary'
                  }`
                }
                title={label}
              >
                <Icon className="w-5 h-5" />
              </NavLink>
            ))}
          </div>

          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary-400 to-primary-600" />
            <span className="text-sm font-medium text-text-secondary hidden sm:block">
              Admin
            </span>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
