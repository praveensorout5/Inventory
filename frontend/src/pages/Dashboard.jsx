/**
 * Dashboard page – shows summary statistics cards and a low-stock items table.
 */
import { useState, useEffect } from 'react';
import {
  CubeIcon,
  UsersIcon,
  ClipboardDocumentListIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';
import { getDashboardStats } from '../services/dashboardService';
import Spinner from '../components/Spinner';

const statCards = [
  {
    key: 'total_products',
    label: 'Total Products',
    Icon: CubeIcon,
    gradient: 'from-indigo-500 to-purple-600',
    bgGlow: 'bg-indigo-500/10',
  },
  {
    key: 'total_customers',
    label: 'Total Customers',
    Icon: UsersIcon,
    gradient: 'from-emerald-500 to-teal-600',
    bgGlow: 'bg-emerald-500/10',
  },
  {
    key: 'total_orders',
    label: 'Total Orders',
    Icon: ClipboardDocumentListIcon,
    gradient: 'from-amber-500 to-orange-600',
    bgGlow: 'bg-amber-500/10',
  },
  {
    key: 'low_stock_products',
    label: 'Low Stock',
    Icon: ExclamationTriangleIcon,
    gradient: 'from-rose-500 to-pink-600',
    bgGlow: 'bg-rose-500/10',
  },
];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getDashboardStats()
      .then((res) => setStats(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner size="lg" />;

  return (
    <div className="space-y-8">
      {/* Page header */}
      <div>
        <h1 className="text-2xl font-bold text-text-primary">Dashboard</h1>
        <p className="text-sm text-text-secondary mt-1">
          Overview of your inventory and orders
        </p>
      </div>

      {/* Stats cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {statCards.map(({ key, label, Icon, gradient, bgGlow }) => (
          <div
            key={key}
            className="relative overflow-hidden rounded-2xl border border-border bg-surface-card p-5 transition-transform duration-300 hover:scale-[1.02]"
          >
            <div className={`absolute -top-6 -right-6 w-24 h-24 rounded-full ${bgGlow} blur-2xl`} />
            <div className="relative flex items-center justify-between">
              <div>
                <p className="text-sm text-text-secondary">{label}</p>
                <p className="text-3xl font-bold mt-1 text-text-primary">
                  {stats?.[key] ?? 0}
                </p>
              </div>
              <div
                className={`w-12 h-12 rounded-xl bg-gradient-to-br ${gradient} flex items-center justify-center shadow-lg`}
              >
                <Icon className="w-6 h-6 text-white" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Low stock items table */}
      {stats?.low_stock_items?.length > 0 && (
        <div className="rounded-2xl border border-border bg-surface-card overflow-hidden">
          <div className="px-6 py-4 border-b border-border flex items-center gap-2">
            <ExclamationTriangleIcon className="w-5 h-5 text-warning" />
            <h2 className="text-base font-semibold text-text-primary">
              Low Stock Alert
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-text-secondary">
                  <th className="text-left px-6 py-3 font-medium">Product</th>
                  <th className="text-left px-6 py-3 font-medium">SKU</th>
                  <th className="text-right px-6 py-3 font-medium">Stock</th>
                </tr>
              </thead>
              <tbody>
                {stats.low_stock_items.map((item) => (
                  <tr
                    key={item.id}
                    className="border-b border-border/50 hover:bg-surface-hover/50 transition-colors"
                  >
                    <td className="px-6 py-3 text-text-primary font-medium">
                      {item.name}
                    </td>
                    <td className="px-6 py-3 text-text-secondary">
                      <code className="px-2 py-0.5 rounded bg-surface-hover text-xs">
                        {item.sku}
                      </code>
                    </td>
                    <td className="px-6 py-3 text-right">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-danger/10 text-danger">
                        {item.stock_quantity} left
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
