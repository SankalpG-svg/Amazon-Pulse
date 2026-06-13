import { fetchProducts } from '../api/catalog.js';
import { addToCart } from '../state/cart.js';
import { formatCurrency, renderStars } from '../utils/format.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';
import { clearCategoryFilter } from './categories.js';

let currentSort = 'default';
let currentCategory = null;
let currentSearch = null;
let currentTitle = null;

function skeletonGrid(count = 8) {
  return Array(count).fill(0).map(() => `
    <div class="skeleton-card">
      <div class="sk-img skeleton"></div>
      <div class="sk-body">
        <div class="sk-line skeleton w-80"></div>
        <div class="sk-line skeleton w-60"></div>
        <div class="sk-line skeleton w-40"></div>
      </div>
    </div>
  `).join('');
}

function productCard(p) {
  const discount = Math.round(((p.mrp - p.price) / p.mrp) * 100);
  return `
    <div class="product-card" data-sku="${p.sku}">
      ${discount > 0 ? `<div class="product-badge">-${discount}%</div>` : ''}
      <div class="product-img-wrap">${p.emoji}</div>
      <div class="product-body">
        <div class="product-category">${p.category}</div>
        <div class="product-name">${p.name}</div>
        <div class="stars">
          <span class="stars-icons">${renderStars(p.rating)}</span>
          <span class="stars-count">(${p.reviews.toLocaleString()})</span>
        </div>
        <div class="price-row">
          <span class="price-symbol">₹</span>
          <span class="price-main">${p.price}</span>
          ${p.mrp > p.price ? `<span class="price-mrp">₹${p.mrp}</span><span class="price-save">Save ₹${p.mrp - p.price}</span>` : ''}
        </div>
        <div class="eta-row">⚡ Delivers in ${p.eta_minutes} min</div>
        <div class="product-actions">
          <button class="add-cart-btn" data-action="add" data-sku="${p.sku}">Add to Cart</button>
          <button class="buy-now-btn" data-action="buy" data-sku="${p.sku}">Buy Now</button>
        </div>
      </div>
    </div>
  `;
}

function bindProductActions(products) {
  const lookup = new Map(products.map((p) => [p.sku, p]));
  document.querySelectorAll('[data-action][data-sku]').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const p = lookup.get(btn.dataset.sku);
      if (!p) return;
      const item = {
        sku: p.sku,
        name: p.name,
        price: p.price,
        emoji: p.emoji,
        eta_minutes: p.eta_minutes,
      };
      addToCart(item);
      updateCartBadge();
      showToast(`✓ ${p.name.length > 28 ? `${p.name.slice(0, 28)}…` : p.name} added`);
      if (btn.dataset.action === 'buy') {
        window.dispatchEvent(new CustomEvent('pulse:open-cart'));
      }
    });
  });
}

export async function loadProducts({ category = currentCategory, search = currentSearch, title = currentTitle } = {}) {
  currentCategory = category;
  currentSearch = search;
  if (title !== undefined) currentTitle = title;
  const grid = document.getElementById('product-grid');
  const countEl = document.getElementById('products-count');
  if (!grid) return [];

  grid.innerHTML = skeletonGrid();

  try {
    const data = await fetchProducts({ category, search, sort: currentSort });
    const products = data.products;

    if (title) {
      document.getElementById('products-title').textContent = title;
    }
    countEl.textContent = `${data.count} items`;
    grid.innerHTML = products.length
      ? products.map(productCard).join('')
      : '<div class="section-loading">😕 No products found.</div>';

    bindProductActions(products);
    return products;
  } catch (err) {
    grid.innerHTML = `<div class="section-loading">Failed to load products: ${err.message}</div>`;
    return [];
  }
}

export function initProducts() {
  const sortSelect = document.getElementById('sort-select');
  sortSelect?.addEventListener('change', async () => {
    currentSort = sortSelect.value;
    await loadProducts();
  });

  window.addEventListener('pulse:search', async (e) => {
    const q = e.detail.query;
    if (!q) return;
    clearCategoryFilter();
    await loadProducts({ category: null, search: q, title: `Search: "${q}"` });
    document.getElementById('products-section')?.scrollIntoView({ behavior: 'smooth' });
  });
}
