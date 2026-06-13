import { apiFetch } from './client.js';

export function fetchFrictionlessBuy(userId, category) {
  return apiFetch(`/api/v1/frictionless-buy/${userId}/${category}`);
}

export function fetchAllFrictionless(userId, categories) {
  return Promise.allSettled(
    categories.map((cat) => fetchFrictionlessBuy(userId, cat)),
  );
}
