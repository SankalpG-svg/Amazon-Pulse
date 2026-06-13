import { apiFetch } from './client.js';

export function fetchCategories() {
  return apiFetch('/api/v1/catalog/categories');
}

export function fetchProducts({ category, search, sort } = {}) {
  const params = new URLSearchParams();
  if (category) params.set('category', category);
  if (search) params.set('search', search);
  if (sort) params.set('sort', sort);
  const qs = params.toString();
  return apiFetch(`/api/v1/catalog/products${qs ? `?${qs}` : ''}`);
}

export function fetchProduct(sku) {
  return apiFetch(`/api/v1/catalog/products/${sku}`);
}

export function fetchDeals() {
  return apiFetch('/api/v1/catalog/deals');
}

export function fetchGoals() {
  return apiFetch('/api/v1/catalog/goals');
}

export function fetchConfig() {
  return apiFetch('/api/v1/catalog/config');
}
