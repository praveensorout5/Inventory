/**
 * Orders page – create orders, view order history, update status.
 *
 * The "Create Order" flow:
 *   1. Select a customer from a dropdown.
 *   2. Add products with quantity inputs.
 *   3. Auto-calculates the total.
 *   4. Submit – the backend validates stock and deducts inventory.
 */
import { useState, useEffect, useCallback } from 'react';
import {
  ClipboardDocumentListIcon,
  PlusIcon,
  TrashIcon,
  ChevronDownIcon,
  ChevronUpIcon,
} from '@heroicons/react/24/outline';
import { getOrders, createOrder, updateOrderStatus, deleteOrder } from '../services/orderService';
import { getProducts } from '../services/productService';
import { getCustomers } from '../services/customerService';
import Modal from '../components/Modal';
import Spinner from '../components/Spinner';
import EmptyState from '../components/EmptyState';
import toast from 'react-hot-toast';

const STATUS_COLORS = {
  Pending: 'bg-amber-500/10 text-amber-400',
  Completed: 'bg-emerald-500/10 text-emerald-400',
  Cancelled: 'bg-red-500/10 text-red-400',
};

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [expandedOrder, setExpandedOrder] = useState(null);

  // Create-order form state
  const [selectedCustomer, setSelectedCustomer] = useState('');
  const [orderItems, setOrderItems] = useState([{ product_id: '', quantity: 1 }]);

  const fetchOrders = useCallback(() => {
    setLoading(true);
    getOrders()
      .then((res) => setOrders(res.data))
      .catch(() => toast.error('Failed to load orders'))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => { fetchOrders(); }, [fetchOrders]);

  /* Open create modal – load products & customers */
  const openCreate = async () => {
    try {
      const [pRes, cRes] = await Promise.all([getProducts(), getCustomers()]);
      setProducts(pRes.data);
      setCustomers(cRes.data);
      setSelectedCustomer('');
      setOrderItems([{ product_id: '', quantity: 1 }]);
      setModalOpen(true);
    } catch {
      toast.error('Failed to load products or customers');
    }
  };

  /* Order item helpers */
  const addItem = () => setOrderItems([...orderItems, { product_id: '', quantity: 1 }]);
  const removeItem = (i) => setOrderItems(orderItems.filter((_, idx) => idx !== i));
  const updateItem = (i, field, value) => {
    const items = [...orderItems];
    items[i][field] = value;
    setOrderItems(items);
  };

  /* Calculate total */
  const total = orderItems.reduce((sum, item) => {
    const product = products.find((p) => p.id === Number(item.product_id));
    return sum + (product ? product.price * item.quantity : 0);
  }, 0);

  /* Submit order */
  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedCustomer) { toast.error('Please select a customer'); return; }
    if (orderItems.some((i) => !i.product_id)) { toast.error('Please select a product for each item'); return; }

    setSubmitting(true);
    try {
      await createOrder({
        customer_id: Number(selectedCustomer),
        items: orderItems.map((i) => ({
          product_id: Number(i.product_id),
          quantity: Number(i.quantity),
        })),
      });
      toast.success('Order created successfully');
      setModalOpen(false);
      fetchOrders();
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (typeof detail === 'object' && detail.message) {
        toast.error(`${detail.message}${detail.product ? ` (${detail.product}: ${detail.available} available)` : ''}`);
      } else {
        toast.error(typeof detail === 'string' ? detail : 'Failed to create order');
      }
    } finally {
      setSubmitting(false);
    }
  };

  /* Update status */
  const handleStatusChange = async (orderId, newStatus) => {
    try {
      await updateOrderStatus(orderId, newStatus);
      toast.success(`Order status updated to ${newStatus}`);
      fetchOrders();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to update status');
    }
  };

  /* Delete order */
  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this order?')) return;
    try {
      await deleteOrder(id);
      toast.success('Order deleted');
      fetchOrders();
    } catch {
      toast.error('Failed to delete order');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-text-primary">Orders</h1>
          <p className="text-sm text-text-secondary mt-1">Create and manage orders</p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-orange-600 text-white text-sm font-semibold shadow-lg shadow-amber-500/25 hover:shadow-amber-500/40 transition-all duration-200 hover:scale-[1.02]"
        >
          <PlusIcon className="w-5 h-5" />
          Create Order
        </button>
      </div>

      {/* Orders list */}
      {loading ? (
        <Spinner />
      ) : orders.length === 0 ? (
        <EmptyState
          icon={ClipboardDocumentListIcon}
          title="No orders yet"
          message="Create your first order to get started."
        />
      ) : (
        <div className="space-y-3">
          {orders.map((order) => (
            <div
              key={order.id}
              className="rounded-2xl border border-border bg-surface-card overflow-hidden transition-all duration-200"
            >
              {/* Order header row */}
              <div
                className="flex items-center justify-between px-6 py-4 cursor-pointer hover:bg-surface-hover/30 transition-colors"
                onClick={() => setExpandedOrder(expandedOrder === order.id ? null : order.id)}
              >
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-500 to-orange-600 flex items-center justify-center text-white text-sm font-bold shadow-lg">
                    #{order.id}
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-text-primary">
                      Order #{order.id}
                    </p>
                    <p className="text-xs text-text-muted">
                      {new Date(order.order_date).toLocaleDateString('en-US', {
                        year: 'numeric', month: 'short', day: 'numeric',
                      })}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  <span className="text-sm font-bold text-text-primary">
                    ${Number(order.total_amount).toFixed(2)}
                  </span>
                  <span
                    className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${STATUS_COLORS[order.status] || ''}`}
                  >
                    {order.status}
                  </span>
                  {expandedOrder === order.id ? (
                    <ChevronUpIcon className="w-4 h-4 text-text-muted" />
                  ) : (
                    <ChevronDownIcon className="w-4 h-4 text-text-muted" />
                  )}
                </div>
              </div>

              {/* Expanded details */}
              {expandedOrder === order.id && (
                <div className="border-t border-border px-6 py-4 space-y-4">
                  {/* Items table */}
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="text-text-muted">
                        <th className="text-left py-2 font-medium">Product ID</th>
                        <th className="text-right py-2 font-medium">Qty</th>
                        <th className="text-right py-2 font-medium">Unit Price</th>
                        <th className="text-right py-2 font-medium">Subtotal</th>
                      </tr>
                    </thead>
                    <tbody>
                      {order.items.map((item) => (
                        <tr key={item.id} className="border-t border-border/30">
                          <td className="py-2 text-text-secondary">#{item.product_id}</td>
                          <td className="py-2 text-right text-text-primary">{item.quantity}</td>
                          <td className="py-2 text-right text-text-secondary">
                            ${Number(item.unit_price).toFixed(2)}
                          </td>
                          <td className="py-2 text-right text-text-primary font-medium">
                            ${(item.quantity * item.unit_price).toFixed(2)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {/* Actions */}
                  <div className="flex items-center justify-between pt-2">
                    <div className="flex items-center gap-2">
                      <label className="text-xs text-text-muted">Status:</label>
                      <select
                        value={order.status}
                        onChange={(e) => handleStatusChange(order.id, e.target.value)}
                        className="px-3 py-1.5 rounded-lg border border-border bg-surface text-text-primary text-xs focus:outline-none focus:ring-2 focus:ring-primary-500/50"
                      >
                        {['Pending', 'Completed', 'Cancelled'].map((s) => (
                          <option key={s} value={s}>{s}</option>
                        ))}
                      </select>
                    </div>
                    <button
                      onClick={() => handleDelete(order.id)}
                      className="inline-flex items-center gap-1.5 text-xs text-danger hover:text-red-400 transition-colors"
                    >
                      <TrashIcon className="w-4 h-4" />
                      Delete
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Create order modal */}
      <Modal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Create Order"
      >
        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Customer select */}
          <div>
            <label className="block text-xs font-medium text-text-secondary mb-1.5">
              Customer
            </label>
            <select
              value={selectedCustomer}
              onChange={(e) => setSelectedCustomer(e.target.value)}
              required
              className="w-full px-3 py-2.5 rounded-xl border border-border bg-surface text-text-primary text-sm focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition"
            >
              <option value="">Select a customer...</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.full_name} ({c.email})
                </option>
              ))}
            </select>
          </div>

          {/* Order items */}
          <div>
            <label className="block text-xs font-medium text-text-secondary mb-2">
              Products
            </label>
            <div className="space-y-3">
              {orderItems.map((item, i) => (
                <div key={i} className="flex items-center gap-2">
                  <select
                    value={item.product_id}
                    onChange={(e) => updateItem(i, 'product_id', e.target.value)}
                    required
                    className="flex-1 px-3 py-2.5 rounded-xl border border-border bg-surface text-text-primary text-sm focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition"
                  >
                    <option value="">Select product...</option>
                    {products.map((p) => (
                      <option key={p.id} value={p.id}>
                        {p.name} (Stock: {p.stock_quantity}) — ${Number(p.price).toFixed(2)}
                      </option>
                    ))}
                  </select>
                  <input
                    type="number"
                    min="1"
                    value={item.quantity}
                    onChange={(e) => updateItem(i, 'quantity', e.target.value)}
                    required
                    className="w-20 px-3 py-2.5 rounded-xl border border-border bg-surface text-text-primary text-sm text-center focus:outline-none focus:ring-2 focus:ring-amber-500/50 transition"
                  />
                  {orderItems.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeItem(i)}
                      className="p-2 rounded-lg text-danger hover:bg-danger/10 transition-colors"
                    >
                      <TrashIcon className="w-4 h-4" />
                    </button>
                  )}
                </div>
              ))}
            </div>
            <button
              type="button"
              onClick={addItem}
              className="mt-2 text-xs text-primary-400 hover:text-primary-300 font-medium transition-colors"
            >
              + Add another product
            </button>
          </div>

          {/* Total */}
          <div className="flex items-center justify-between px-4 py-3 rounded-xl bg-surface-hover/50 border border-border">
            <span className="text-sm text-text-secondary">Estimated Total</span>
            <span className="text-lg font-bold text-text-primary">
              ${total.toFixed(2)}
            </span>
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-3">
            <button
              type="button"
              onClick={() => setModalOpen(false)}
              className="px-4 py-2 rounded-xl border border-border text-text-secondary text-sm hover:bg-surface-hover transition"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-amber-500 to-orange-600 text-white text-sm font-semibold shadow-lg shadow-amber-500/25 disabled:opacity-50 transition hover:scale-[1.02]"
            >
              {submitting ? 'Creating...' : 'Place Order'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
