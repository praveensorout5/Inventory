/**
 * Order service – wraps all /orders API calls.
 */
import API from './api';

export const getOrders = () => API.get('/orders/');

export const getOrder = (id) => API.get(`/orders/${id}`);

export const createOrder = (data) => API.post('/orders/', data);

export const updateOrderStatus = (id, status) =>
  API.put(`/orders/${id}`, { status });

export const deleteOrder = (id) => API.delete(`/orders/${id}`);
