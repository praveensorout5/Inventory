/**
 * Axios instance pre-configured with the backend URL from environment variables.
 *
 * Every service module imports this instance so the base URL is set in one place.
 */
import axios from 'axios';

const API = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api`,
  headers: { 'Content-Type': 'application/json' },
});

export default API;
