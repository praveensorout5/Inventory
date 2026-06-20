/**
 * Product service – wraps all /products API calls.
 */
import API from './api';

export const getProducts = (search = '') =>
  API.get('/products/', { params: search ? { search } : {} });

export const getProduct = (id) => API.get(`/products/${id}`);

export const createProduct = (data) => API.post('/products/', data);

export const updateProduct = (id, data) => API.put(`/products/${id}`, data);

export const deleteProduct = (id) => API.delete(`/products/${id}`);
