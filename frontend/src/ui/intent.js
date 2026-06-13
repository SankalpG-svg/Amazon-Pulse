import { resolveIntent, extractIntent } from '../api/intent.js';
import { addManyToCart } from '../state/cart.js';
import { getProduct } from '../state/app.js';
import { showToast } from './toast.js';
import { updateCartBadge } from './header.js';

let selectedGoal = null;

function renderGoalChips(goals) {
  const container = document.getElementById('goal-chips');
  if (!container) return;

  container.innerHTML = goals.map((g) => `
    <button class="goal-chip" data-goal="${g.id}">${g.chip_label}</button>
  `).join('');

  container.querySelectorAll('.goal-chip').forEach((chip) => {
    chip.addEventListener('click', () => selectGoal(chip.dataset.goal));
  });
}

function selectGoal(goal) {
  selectedGoal = goal;
  document.querySelectorAll('.goal-chip').forEach((c) => {
    c.classList.toggle('active', c.dataset.goal === goal);
  });
  resolveAndRender(goal);
}

async function resolveAndRender(goal) {
  const resultEl = document.getElementById('goal-result');
  const grid = document.getElementById('goal-items-grid');
  const windowMin = Number(document.getElementById('delivery-window')?.value || 60);
  const budgetRaw = document.getElementById('budget-input')?.value;
  const constraints = budgetRaw ? { budget: Number(budgetRaw) } : null;

  resultEl?.classList.add('visible');
  grid.innerHTML = '<div class="section-loading"><div class="spinner"></div>Building your cart…</div>';

  try {
    const data = await resolveIntent(goal, windowMin, constraints);
    renderGoalResult(data);
  } catch (err) {
    grid.innerHTML = `<div class="section-loading">Could not resolve goal: ${err.message}</div>`;
  }
}

function renderGoalResult(data) {
  const meta = {
    baking_chocolate_cake: { icon: '🎂', label: 'Bake a Chocolate Cake' },
    hosting_guests: { icon: '🥳', label: 'Hosting Guests' },
    post_workout_recovery: { icon: '💪', label: 'Post Workout Recovery' },
    movie_night: { icon: '🎬', label: 'Movie Night' },
    caught_in_rain: { icon: '🌧', label: 'Caught in Rain' },
  }[data.goal] || { icon: '🛒', label: data.goal };

  document.getElementById('goal-result-title').textContent = `${meta.icon} ${meta.label}`;
  document.getElementById('goal-confidence').textContent = data.confidence_label;
  document.getElementById('goal-fulfillment').textContent =
    `${Math.round(data.fulfillment_score * 100)}% roles covered · ${data.max_eta_minutes} min ETA`;
  document.getElementById('goal-total-price').textContent = `₹${Math.round(data.total_price)}`;

  const grid = document.getElementById('goal-items-grid');
  grid.innerHTML = data.cart_items.map((item) => {
    const emoji = getProduct(item.sku)?.emoji || '📦';
    return `
      <div class="goal-item-card">
        <div class="goal-item-emoji">${emoji}</div>
        <div class="goal-item-name">${item.name}</div>
        <div class="goal-item-price">₹${item.price}</div>
        <div class="goal-item-eta">⚡ ${item.eta_minutes} min</div>
        <div class="goal-item-role">${item.role_in_goal.replace(/_/g, ' ')}</div>
      </div>
    `;
  }).join('');

  document.getElementById('goal-add-all-btn').onclick = () => {
    const items = data.cart_items.map((item) => ({
      sku: item.sku,
      name: item.name,
      price: item.price,
      emoji: getProduct(item.sku)?.emoji || '📦',
      eta_minutes: item.eta_minutes,
    }));
    addManyToCart(items);
    updateCartBadge();
    showToast(`${meta.icon} All ${items.length} items added to cart!`);
  };
}

async function handleExtract() {
  const text = document.getElementById('nlp-text')?.value.trim();
  if (!text) {
    showToast('Please type something first!', 'warning');
    return;
  }

  const slotsEl = document.getElementById('extracted-slots');
  slotsEl.innerHTML = '<div class="section-loading"><div class="spinner"></div>Detecting intent…</div>';

  try {
    const data = await extractIntent(text);

    if (data.fallback_used || !data.matched_goal) {
      slotsEl.innerHTML = '';
      showToast("🤔 Couldn't detect a goal. Try: 'baking a cake tonight'", 'warning');
      return;
    }

    const pct = Math.round(data.confidence * 100);
    const slotsHtml = data.slots.length
      ? data.slots.map((s) => `<span class="slot-chip">${s.key}: ${s.value}</span>`).join('')
      : '<span class="slot-chip muted">No extra slots detected</span>';

    slotsEl.innerHTML = `
      <div class="extracted-meta">
        <span class="confidence-badge">${pct}% match</span>
        ${data.matched_keywords.map((k) => `<span class="slot-chip keyword">${k}</span>`).join('')}
        ${slotsHtml}
      </div>
    `;

    showToast(`✦ Detected: ${data.matched_goal.replace(/_/g, ' ')} (${pct}% confident)`);
    selectGoal(data.matched_goal);
  } catch (err) {
    slotsEl.innerHTML = '';
    showToast(`Intent detection failed: ${err.message}`, 'warning');
  }
}

export function initIntent(goals) {
  renderGoalChips(goals);
  document.getElementById('nlp-btn')?.addEventListener('click', handleExtract);
  document.getElementById('nlp-text')?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') handleExtract();
  });
  document.getElementById('delivery-window')?.addEventListener('change', () => {
    if (selectedGoal) resolveAndRender(selectedGoal);
  });
  document.getElementById('budget-input')?.addEventListener('change', () => {
    if (selectedGoal) resolveAndRender(selectedGoal);
  });
}
