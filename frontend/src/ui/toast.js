export function showToast(msg, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.textContent = msg;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

export function setApiStatus(online, message) {
  const status = document.getElementById('api-status');
  const dot = document.getElementById('api-dot');
  const label = document.getElementById('api-status-text');
  if (!status || !dot || !label) return;

  status.classList.add('visible');
  dot.className = `api-dot ${online ? 'connected' : 'error'}`;
  label.textContent = message;

  if (online) {
    setTimeout(() => status.classList.remove('visible'), 3000);
  }
}
