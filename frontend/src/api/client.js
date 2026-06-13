const DEFAULT_BASE = '';

export function getBaseUrl() {
  return import.meta.env.VITE_API_BASE_URL ?? DEFAULT_BASE;
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function apiFetch(path, options = {}) {
  const res = await fetch(`${getBaseUrl()}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
    signal: AbortSignal.timeout(options.timeout ?? 8000),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new ApiError(err.detail || `HTTP ${res.status}`, res.status);
  }

  if (res.status === 204) return null;
  return res.json();
}

export async function checkHealth() {
  return apiFetch('/api/health');
}
