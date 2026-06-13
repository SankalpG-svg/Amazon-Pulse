import { subscribe, getCart, getCartTotal, getMaxEta, updateCartQty, clearCart } from '../state/cart.js';
import { formatCurrency } from '../utils/format.js';
import { placeOrder } from '../api/checkout.js';
import { getState } from '../state/app.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';

function renderCartItems(cart) {
  return cart.map((i) => `
    <div class="cart-item">
      <div class="cart-item-img">${i.emoji}</div>
      <div class="cart-item-info">
        <div class="cart-item-name">${i.name}</div>
        <div class="cart-item-price">${formatCurrency(i.price)}</div>
        <div class="cart-item-qty">
          <button class="qty-btn" data-sku="${i.sku}" data-delta="-1">−</button>
          <span class="qty-num">${i.qty}</span>
          <button class="qty-btn" data-sku="${i.sku}" data-delta="1">+</button>
        </div>
      </div>
    </div>
  `).join('');
}

function bindQtyButtons() {
  document.querySelectorAll('.qty-btn').forEach((btn) => {
    btn.onclick = () => {
      updateCartQty(btn.dataset.sku, Number(btn.dataset.delta));
      updateCartBadge();
    };
  });
}

function updateCartUI(cart) {
  const total = getCartTotal();
  const maxEta = getMaxEta();
  const count = cart.reduce((s, i) => s + i.qty, 0);

  ['cart-subtotal', 'drawer-subtotal', 'modal-subtotal'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.textContent = formatCurrency(total);
  });

  const etaEl = document.getElementById('sidebar-eta');
  const etaTxt = document.getElementById('sidebar-eta-text');
  if (etaEl && etaTxt) {
    if (cart.length && maxEta) {
      etaEl.style.display = 'flex';
      etaTxt.textContent = `Estimated delivery in ${maxEta} min`;
    } else {
      etaEl.style.display = 'none';
    }
  }

  const hasItems = cart.length > 0;
  const itemsHtml = hasItems ? renderCartItems(cart) : '';

  ['cart-items-list', 'drawer-items-list', 'modal-cart-items'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.innerHTML = itemsHtml;
  });

  ['cart-empty-state', 'drawer-empty-state'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.style.display = hasItems ? 'none' : 'flex';
  });

  ['cart-items-list', 'cart-footer'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.style.display = hasItems ? (id === 'cart-footer' ? 'block' : 'block') : 'none';
  });

  bindQtyButtons();
}

export function initCart() {
  subscribe(updateCartUI);
  updateCartUI(getCart());

  document.getElementById('clear-cart-btn')?.addEventListener('click', () => {
    clearCart();
    updateCartBadge();
    showToast('Cart cleared', 'warning');
  });

  document.getElementById('drawer-close')?.addEventListener('click', closeCartDrawer);
  document.getElementById('cart-drawer-overlay')?.addEventListener('click', closeCartDrawer);

  window.addEventListener('pulse:open-cart', openCartDrawer);

  document.querySelectorAll('.checkout-btn').forEach((btn) => {
    btn.addEventListener('click', openCheckoutModal);
  });

  document.getElementById('checkout-modal-close')?.addEventListener('click', closeCheckoutModal);
  document.getElementById('checkout-modal-overlay')?.addEventListener('click', closeCheckoutModal);
  document.getElementById('place-order-btn')?.addEventListener('click', handlePlaceOrder);
}

function openCartDrawer() {
  document.getElementById('cart-drawer')?.classList.add('open');
}

function closeCartDrawer() {
  document.getElementById('cart-drawer')?.classList.remove('open');
}

function openCheckoutModal() {
  const cart = getCart();
  if (!cart.length) {
    showToast('Your cart is empty', 'warning');
    return;
  }
  updateCartUI(cart);
  document.getElementById('checkout-modal')?.classList.add('open');
}

function closeCheckoutModal() {
  document.getElementById('checkout-modal')?.classList.remove('open');
}

async function handlePlaceOrder() {
  const cart = getCart();
  if (!cart.length) return;

  const btn = document.getElementById('place-order-btn');
  btn.disabled = true;
  btn.textContent = 'Placing order…';

  try {
    const { config, currentUser } = getState();
    const result = await placeOrder({
      userId: currentUser,
      items: cart,
      deliveryPincode: config?.delivery_pincode || '560001',
    });

    document.getElementById('order-success').classList.add('visible');
    document.getElementById('order-success-text').textContent =
      `${result.message} Order ${result.order_id} · ETA ${result.estimated_delivery_minutes} min`;

    clearCart();
    updateCartBadge();
    closeCheckoutModal();
    closeCartDrawer();
    showToast(`🎉 Order ${result.order_id} confirmed!`);
  } catch (err) {
    showToast(`Checkout failed: ${err.message}`, 'warning');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Place Order';
  }
}
