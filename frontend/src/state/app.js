let state = {
  apiOnline: false,
  currentUser: 'user_101',
  config: null,
  products: [],
  productLookup: new Map(),
  categories: [],
  goals: [],
  deals: [],
  frictionlessCategories: ['milk', 'bread', 'eggs'],
};

const listeners = new Set();

export function getState() {
  return state;
}

export function setState(patch) {
  state = { ...state, ...patch };
  if (patch.products) {
    state.productLookup = new Map(patch.products.map((p) => [p.sku, p]));
  }
  listeners.forEach((fn) => fn(state));
}

export function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function getProduct(sku) {
  return state.productLookup.get(sku) ?? null;
}

export function setCurrentUser(userId) {
  setState({ currentUser: userId });
}
