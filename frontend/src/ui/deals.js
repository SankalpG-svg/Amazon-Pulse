import { fetchDeals } from '../api/catalog.js';
import { addToCart } from '../state/cart.js';
import { getProduct } from '../state/app.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';

function renderDeal(d) {
  const savings = d.mrp - d.price;
  const pct = Math.round((savings / d.mrp) * 100);
  return `
    <div class="deal-card">
      <div class="deal-card-header">
        ${d.tag}
        <span class="deal-save-badge">-${pct}%</span>
      </div>
      <div class="deal-card-body">
        <div class="deal-items-preview">${d.items_preview.join('')}</div>
        <div class="deal-name">${d.title}</div>
        <div class="deal-pricing">
          <span class="deal-price-new">₹${d.price}</span>
          <span class="deal-price-old">₹${d.mrp}</span>
        </div>
        <div class="deal-you-save">You save ₹${savings}</div>
        <button class="deal-btn" data-deal-id="${d.id}">Add Combo to Cart</button>
      </div>
    </div>
  `;
}

function bindDeals(deals) {
  const lookup = new Map(deals.map((d) => [d.id, d]));
  document.querySelectorAll('[data-deal-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const deal = lookup.get(btn.dataset.dealId);
      if (!deal) return;
      deal.skus.forEach((sku) => {
        const p = getProduct(sku);
        if (p) {
          addToCart({
            sku: p.sku,
            name: p.name,
            price: p.price,
            emoji: p.emoji,
            eta_minutes: p.eta_minutes,
          });
        }
      });
      updateCartBadge();
      showToast(`🔥 ${deal.title} added to cart!`);
    });
  });
}

export async function loadDeals() {
  const grid = document.getElementById('deal-grid');
  if (!grid) return;

  try {
    const deals = await fetchDeals();
    grid.innerHTML = deals.map(renderDeal).join('');
    bindDeals(deals);
    return deals;
  } catch (err) {
    grid.innerHTML = `<div class="section-loading">Failed to load deals: ${err.message}</div>`;
    return [];
  }
}

export function startDealTimer() {
  let secs = 3 * 3600 + 42 * 60 + 17;
  setInterval(() => {
    secs = Math.max(0, secs - 1);
    const h = String(Math.floor(secs / 3600)).padStart(2, '0');
    const m = String(Math.floor((secs % 3600) / 60)).padStart(2, '0');
    const s = String(secs % 60).padStart(2, '0');
    const el = document.getElementById('deal-timer');
    if (el) el.textContent = `${h}:${m}:${s}`;
  }, 1000);
}
