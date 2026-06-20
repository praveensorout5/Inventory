/**
 * Customer service – wraps all /customers API calls.
 */
import API from './api';

export const getCustomers = (search = '') =>
  API.get('/customers/', { params: search ? { search } : {} });

export const getCustomer = (id) => API.get(`/customers/${id}`);

export const createCustomer = (data) => API.post('/customers/', data);

export const updateCustomer = (id, data) => API.put(`/customers/${id}`, data);

export const deleteCustomer = (id) => API.delete(`/customers/${id}`);
