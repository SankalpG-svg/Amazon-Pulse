import { apiFetch } from './client.js';

export function resolveIntent(goal, deliveryWindowMinutes = 60, constraints = null) {
  return apiFetch('/api/v1/intent/resolve', {
    method: 'POST',
    body: JSON.stringify({
      goal,
      delivery_window_minutes: deliveryWindowMinutes,
      constraints,
    }),
  });
}

export function extractIntent(text) {
  return apiFetch('/api/v1/intent/extract', {
    method: 'POST',
    body: JSON.stringify({ text }),
  });
}
