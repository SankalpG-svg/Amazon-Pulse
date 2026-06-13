import { scrollToSection } from '../utils/format.js';

let activeCategory = null;

export function renderCategories(categories, onFilter) {
  const grid = document.getElementById('cat-grid');
  if (!grid) return;

  grid.innerHTML = categories.map((c) => `
    <div class="cat-tile" data-cat="${c.id}">
      <div class="cat-circle">${c.emoji}</div>
      <div class="cat-name">${c.name}</div>
    </div>
  `).join('');

  grid.querySelectorAll('.cat-tile').forEach((tile) => {
    tile.addEventListener('click', () => {
      const catId = tile.dataset.cat;
      grid.querySelectorAll('.cat-tile').forEach((t) => t.classList.remove('active'));

      if (activeCategory === catId) {
        activeCategory = null;
        onFilter(null);
        document.getElementById('products-title').textContent = 'Fresh Picks for You';
      } else {
        activeCategory = catId;
        tile.classList.add('active');
        const cat = categories.find((c) => c.id === catId);
        document.getElementById('products-title').textContent = `${cat?.emoji || ''} ${cat?.name || catId}`;
        onFilter(catId);
      }
      scrollToSection('products-section');
    });
  });
}

export function clearCategoryFilter() {
  activeCategory = null;
  document.querySelectorAll('.cat-tile').forEach((t) => t.classList.remove('active'));
}
