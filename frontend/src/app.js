import { checkHealth } from './api/client.js';
import { fetchConfig, fetchGoals, fetchProducts, fetchCategories } from './api/catalog.js';
import { setState } from './state/app.js';
import { setApiStatus, showToast } from './ui/toast.js';
import { renderHeader, bindMobileNav } from './ui/header.js';
import { renderCategories } from './ui/categories.js';
import { loadProducts, initProducts } from './ui/products.js';
import { initIntent } from './ui/intent.js';
import { initFrictionless } from './ui/frictionless.js';
import { loadDeals, startDealTimer } from './ui/deals.js';
import { initPredictor } from './ui/predictor.js';
import { initCart } from './ui/cart.js';

export async function initApp() {
  setApiStatus(false, 'Connecting to API…');

  try {
    await checkHealth();
    setApiStatus(true, 'API connected ✓');
    setState({ apiOnline: true });
  } catch {
    setApiStatus(false, 'API offline — check backend');
    showToast('Backend not reachable. Start with: uvicorn main:app --reload', 'warning');
    setState({ apiOnline: false });
  }

  const [config, goals, categories, productData] = await Promise.all([
    fetchConfig().catch(() => ({
      delivery_city: 'Bengaluru',
      delivery_pincode: '560001',
      frictionless_categories: ['milk', 'bread', 'eggs'],
      demo_users: [
        { id: 'user_101', label: 'User 101 (regular)' },
        { id: 'user_102', label: 'User 102 (new)' },
      ],
    })),
    fetchGoals().catch(() => []),
    fetchCategories().catch(() => []),
    fetchProducts().catch(() => ({ products: [], count: 0 })),
  ]);

  setState({
    config,
    goals,
    categories,
    products: productData.products,
    frictionlessCategories: config.frictionless_categories,
  });

  renderHeader(config);
  bindMobileNav();
  initCart();
  initProducts();

  renderCategories(categories, (catId) => loadProducts({ category: catId }));
  await loadProducts();

  initIntent(goals);
  initFrictionless(config.demo_users, config.frictionless_categories);
  await loadDeals();
  startDealTimer();
  initPredictor(config.demo_users);

  window.addEventListener('pulse:user-changed', (e) => {
    setState({ currentUser: e.detail.userId });
  });
}
