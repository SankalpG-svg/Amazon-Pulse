import { fetchAllFrictionless } from '../api/frictionless.js';
import { addToCart } from '../state/cart.js';
import { getProduct } from '../state/app.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';

const cardState = new Map();

function renderCard(d) {
  const primary = d.predicted_primary_item;
  const emoji = getProduct(primary.sku)?.emoji || '📦';
  const cardId = `${d.user_id}-${d.category}`;

  cardState.set(cardId, { ...d, activeSku: primary.sku, activeItem: primary });

  const swapHtml = d.quick_swaps.map((s) => `
    <button class="swap-chip" data-card="${cardId}" data-sku="${s.sku}" data-label="${s.label}" data-price="${s.price}">
      ${s.label} · ₹${s.price}
    </button>
  `).join('');

  return `
    <div class="frictionless-card predicted" id="${cardId}">
      <div class="fc-emoji" data-emoji="${cardId}">${emoji}</div>
      <div class="fc-category">${d.category}</div>
      <div class="fc-name" data-name="${cardId}">${primary.brand} ${primary.variant}</div>
      <div class="fc-price" data-price="${cardId}">₹${primary.price}</div>
      <div class="fc-source ${d.source}">${d.source === 'user_history' ? '✓ Your usual' : '⭐ Top pick'}</div>
      <div class="fc-confidence">${d.confidence_label}</div>
      ${swapHtml ? `<div class="swap-chips">${swapHtml}</div>` : ''}
      <button class="fc-add-btn" data-card="${cardId}">⚡ 1-Tap Add</button>
    </div>
  `;
}

function bindFrictionlessEvents() {
  document.querySelectorAll('.swap-chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      const cardId = chip.dataset.card;
      const state = cardState.get(cardId);
      if (!state) return;

      const swap = state.quick_swaps.find((s) => s.sku === chip.dataset.sku);
      if (!swap) return;

      state.activeSku = swap.sku;
      state.activeItem = {
        ...state.predicted_primary_item,
        sku: swap.sku,
        brand: swap.label.replace('Switch to ', '').split(' ')[0],
        variant: swap.label.replace('Switch to ', '').replace(/^\\S+\\s/, ''),
        price: swap.price,
      };

      const emoji = getProduct(swap.sku)?.emoji || '📦';
      document.querySelector(`[data-emoji="${cardId}"]`).textContent = emoji;
      document.querySelector(`[data-name="${cardId}"]`).textContent = swap.label.replace('Switch to ', '');
      document.querySelector(`[data-price="${cardId}"]`).textContent = `₹${swap.price}`;
      showToast(`↔ Switched to ${swap.label}`);
    });
  });

  document.querySelectorAll('.fc-add-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const state = cardState.get(btn.dataset.card);
      if (!state) return;
      const item = state.activeItem;
      const emoji = getProduct(item.sku)?.emoji || '📦';
      addToCart({
        sku: item.sku,
        name: `${item.brand} ${item.variant}`,
        price: item.price,
        emoji,
        eta_minutes: 12,
      });
      updateCartBadge();
      showToast(`⚡ ${item.brand} added to cart`);
    });
  });
}

export async function loadFrictionless(userId, categories) {
  const grid = document.getElementById('frictionless-grid');
  if (!grid) return;

  grid.innerHTML = '<div class="section-loading"><div class="spinner"></div>Loading your staples…</div>';

  const results = await fetchAllFrictionless(userId, categories);
  const cards = results
    .map((r, i) => (r.status === 'fulfilled' ? r.value : null))
    .filter(Boolean);

  if (!cards.length) {
    grid.innerHTML = '<div class="section-loading">No frictionless predictions available.</div>';
    return;
  }

  grid.innerHTML = cards.map(renderCard).join('');
  bindFrictionlessEvents();
}

export function initFrictionless(demoUsers, categories) {
  const tabs = document.getElementById('frictionless-user-tabs');
  if (!tabs) return;

  tabs.innerHTML = demoUsers.map((u, i) => `
    <button class="user-tab${i === 0 ? ' active' : ''}" data-uid="${u.id}">👤 ${u.label}</button>
  `).join('');

  let currentUser = demoUsers[0]?.id || 'user_101';

  tabs.querySelectorAll('.user-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      tabs.querySelectorAll('.user-tab').forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');
      currentUser = tab.dataset.uid;
      loadFrictionless(currentUser, categories);
      window.dispatchEvent(new CustomEvent('pulse:user-changed', { detail: { userId: currentUser } }));
    });
  });

  loadFrictionless(currentUser, categories);
}
