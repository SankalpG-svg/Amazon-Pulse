import { apiFetch } from './client.js';

export function fetchStockoutAlerts(userId) {
  return apiFetch(`/api/v1/predict/stockouts/${userId}`);
}
