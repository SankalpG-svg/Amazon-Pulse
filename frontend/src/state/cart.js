const listeners = new Set();

let cart = loadCart();

function loadCart() {
  try {
    const raw = localStorage.getItem('pulse_cart');
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function persist() {
  localStorage.setItem('pulse_cart', JSON.stringify(cart));
  listeners.forEach((fn) => fn(cart));
}

export function getCart() {
  return cart;
}

export function getCartCount() {
  return cart.reduce((sum, item) => sum + item.qty, 0);
}

export function getCartTotal() {
  return cart.reduce((sum, item) => sum + item.price * item.qty, 0);
}

export function getMaxEta() {
  return cart.length ? Math.max(...cart.map((i) => i.eta_minutes)) : 0;
}

export function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function addToCart(item) {
  const existing = cart.find((c) => c.sku === item.sku);
  if (existing) {
    existing.qty += item.qty ?? 1;
  } else {
    cart.push({ ...item, qty: item.qty ?? 1 });
  }
  persist();
}

export function addManyToCart(items) {
  items.forEach((item) => addToCart({ ...item, qty: 1 }));
}

export function updateCartQty(sku, delta) {
  const idx = cart.findIndex((c) => c.sku === sku);
  if (idx === -1) return;
  cart[idx].qty += delta;
  if (cart[idx].qty <= 0) cart.splice(idx, 1);
  persist();
}

export function clearCart() {
  cart = [];
  persist();
}
