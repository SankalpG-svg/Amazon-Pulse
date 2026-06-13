import { fetchStockoutAlerts } from '../api/predict.js';
import { addToCart } from '../state/cart.js';
import { getProduct } from '../state/app.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';

function renderAlert(a) {
  const emoji = getProduct(a.sku)?.emoji || '📦';
  const urgencyClass = a.urgency_label === 'Overdue' ? 'overdue'
    : a.urgency_label === 'Running low today' ? 'today' : 'soon';
  const pillClass = urgencyClass === 'overdue' ? 'pill-urgency-overdue'
    : urgencyClass === 'today' ? 'pill-urgency-today' : 'pill-urgency-soon';
  const pct = Math.round(a.confidence.score * 100);
  const price = getProduct(a.sku)?.price || 0;

  return `
    <div class="alert-card ${urgencyClass}">
      <div class="alert-emoji">${emoji}</div>
      <div class="alert-body">
        <div class="alert-title">${a.product_name}</div>
        <div class="alert-reason">${a.trigger_reason}</div>
        <div class="alert-meta">
          <span class="alert-pill ${pillClass}">${a.urgency_label}</span>
          <span class="alert-pill pill-confidence">🔬 ${pct}% confidence</span>
        </div>
        <div class="confidence-area-text">${a.confidence.label}</div>
      </div>
      <div class="alert-right">
        <div class="alert-qty">Qty: ${a.recommended_quantity}</div>
        <button class="alert-reorder-btn" data-sku="${a.sku}" data-name="${a.product_name}" data-qty="${a.recommended_quantity}">
          Reorder Now
        </button>
      </div>
    </div>
  `;
}

function bindAlerts() {
  document.querySelectorAll('.alert-reorder-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const p = getProduct(btn.dataset.sku);
      addToCart({
        sku: btn.dataset.sku,
        name: btn.dataset.name,
        price: p?.price || 0,
        emoji: p?.emoji || '📦',
        eta_minutes: p?.eta_minutes || 22,
        qty: Number(btn.dataset.qty) || 1,
      });
      updateCartBadge();
      showToast('💊 Reorder placed!');
    });
  });
}

export async function loadPredictor(userId) {
  const container = document.getElementById('predictor-alerts');
  if (!container) return;

  container.innerHTML = '<div class="section-loading"><div class="spinner"></div>Scanning your history…</div>';

  try {
    const alerts = await fetchStockoutAlerts(userId);
    if (!alerts.length) {
      container.innerHTML = `
        <div class="no-alerts">✅ You're all stocked up! No items due for reorder right now.</div>
      `;
      return;
    }
    container.innerHTML = alerts.map(renderAlert).join('');
    bindAlerts();
  } catch (err) {
    container.innerHTML = `<div class="section-loading">Failed to load reminders: ${err.message}</div>`;
  }
}

export function initPredictor(demoUsers) {
  const selector = document.getElementById('predictor-user-selector');
  if (!selector) return;

  selector.innerHTML = demoUsers.map((u, i) => `
    <button class="predictor-user-btn${i === 0 ? ' active' : ''}" data-uid="${u.id}">👤 ${u.id}</button>
  `).join('');

  let currentUser = demoUsers[0]?.id || 'user_101';
  loadPredictor(currentUser);

  selector.querySelectorAll('.predictor-user-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      selector.querySelectorAll('.predictor-user-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      currentUser = btn.dataset.uid;
      loadPredictor(currentUser);
    });
  });

  window.addEventListener('pulse:user-changed', (e) => {
    const uid = e.detail.userId;
    selector.querySelectorAll('.predictor-user-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.uid === uid);
    });
    loadPredictor(uid);
  });
}
