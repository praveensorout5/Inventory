/**
 * Dashboard service – wraps the /dashboard/stats API call.
 */
import API from './api';

export const getDashboardStats = () => API.get('/dashboard/stats');
