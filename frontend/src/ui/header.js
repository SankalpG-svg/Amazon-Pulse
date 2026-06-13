import { getCartCount } from '../state/cart.js';
import { scrollToSection } from '../utils/format.js';
import { showToast } from './toast.js';

export function renderHeader(config) {
  const subnav = document.getElementById('header-subnav');
  if (subnav) {
    subnav.innerHTML = `
      <span class="subnav-delivery">⚡ 10-min delivery</span>
      <span class="subnav-link active" data-section="categories">All Categories</span>
      <span class="subnav-link" data-section="products-section">Fresh Picks</span>
      <span class="subnav-link" data-section="intent-section">Shop by Goal</span>
      <span class="subnav-link" data-section="frictionless-section">1-Tap Reorder</span>
      <span class="subnav-link" data-section="deal-zone">Today's Deals</span>
      <span class="subnav-link" data-section="predictor-section">Reminders</span>
    `;

    subnav.querySelectorAll('[data-section]').forEach((link) => {
      link.addEventListener('click', () => {
        subnav.querySelectorAll('.subnav-link').forEach((l) => l.classList.remove('active'));
        link.classList.add('active');
        scrollToSection(link.dataset.section);
      });
    });
  }

  const locationBtn = document.getElementById('location-btn');
  if (locationBtn && config) {
    locationBtn.querySelector('.location-bottom').innerHTML =
      `<span class="location-icon">📍</span> ${config.delivery_city} ${config.delivery_pincode}`;
  }

  document.getElementById('main-search')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      window.dispatchEvent(new CustomEvent('pulse:search', {
        detail: { query: e.target.value.trim() },
      }));
    }
  });

  document.getElementById('search-btn')?.addEventListener('click', () => {
    const q = document.getElementById('main-search')?.value.trim();
    window.dispatchEvent(new CustomEvent('pulse:search', { detail: { query: q } }));
  });

  document.getElementById('cart-btn')?.addEventListener('click', () => {
    window.dispatchEvent(new CustomEvent('pulse:open-cart'));
  });

  document.getElementById('hero-shop-btn')?.addEventListener('click', () => scrollToSection('categories'));
  document.getElementById('hero-goal-btn')?.addEventListener('click', () => scrollToSection('intent-section'));

  updateCartBadge();
}

export function updateCartBadge() {
  const count = getCartCount();
  ['cart-count', 'mobile-cart-count', 'drawer-count'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.textContent = count;
  });

  const badge = document.getElementById('cart-count');
  if (badge) {
    badge.classList.add('bump');
    setTimeout(() => badge.classList.remove('bump'), 350);
  }
}

export function bindMobileNav() {
  document.querySelectorAll('.mobile-nav-item[data-section]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.mobile-nav-item').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      scrollToSection(btn.dataset.section);
    });
  });

  document.getElementById('mobile-cart-btn')?.addEventListener('click', () => {
    window.dispatchEvent(new CustomEvent('pulse:open-cart'));
  });
}
