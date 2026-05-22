(function () {
  if (!localStorage.getItem("lookie_current_user")) {
    window.location.href = "login.html";
    return;
  }

  const API_BASE = window.TRYON_API_BASE || 'http://127.0.0.1:5000/api';
  const TYPE_LABELS = {
    top: '上装',
    bottom: '下装',
    dress: '连衣裙'
  };

  const currentUser = getCurrentUser();
  const wardrobeGrid = document.getElementById('wardrobeGrid');
  const totalCount = document.getElementById('totalCount');
  const categoryStats = document.getElementById('categoryStats');

  function getCurrentUser() {
    try {
      return JSON.parse(localStorage.getItem("lookie_current_user")) || {};
    } catch (error) {
      return {};
    }
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text || '';
    return div.innerHTML;
  }

  async function readJson(response) {
    try {
      return await response.json();
    } catch (error) {
      return {};
    }
  }

  function renderStats(items) {
    const counts = {top: 0, bottom: 0, dress: 0};
    items.forEach((item) => {
      if (Object.prototype.hasOwnProperty.call(counts, item.category)) {
        counts[item.category] += 1;
      }
    });

    totalCount.textContent = items.length;
    categoryStats.innerHTML = Object.keys(TYPE_LABELS).map((type) => (
      `<span class="category-tag">${TYPE_LABELS[type]}(${counts[type]})</span>`
    )).join('');
  }

  function renderEmpty(message) {
    wardrobeGrid.innerHTML = `
      <div class="empty-area" style="width:100%;">
        <div style="font-size:42px; margin-bottom:10px;">👚</div>
        <div style="color:#C2768A;">${escapeHtml(message)}</div>
        <button class="btn-mini" onclick="window.location.href='upload.html'">+ 上传第一件衣服</button>
      </div>
    `;
  }

  function renderItems(items) {
    renderStats(items);

    if (!items.length) {
      renderEmpty('衣橱里还没有单品');
      return;
    }

    wardrobeGrid.innerHTML = items.map((item) => `
      <div class="clothes-item">
        <img class="clothes-image" src="${escapeHtml(item.image_oss_url)}" alt="${escapeHtml(item.item_name)}">
        <div class="clothes-name">${escapeHtml(item.item_name)}</div>
        <div class="clothes-meta">${TYPE_LABELS[item.category] || item.category}</div>
        ${item.tags && item.tags.length ? `<div class="clothes-meta">${item.tags.map((tag) => `#${escapeHtml(tag)}`).join(' ')}</div>` : ''}
        <button type="button" class="delete-clothes" data-id="${item.id}">删除</button>
      </div>
    `).join('');

    wardrobeGrid.querySelectorAll('.delete-clothes').forEach((button) => {
      button.addEventListener('click', () => deleteWardrobeItem(button.dataset.id));
    });
  }

  async function loadWardrobeItems() {
    const account = currentUser.account || '';
    const query = account ? `?user_account=${encodeURIComponent(account)}` : '';

    try {
      const response = await fetch(`${API_BASE}/wardrobe/items${query}`);
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '读取衣橱失败');
      }
      renderItems(data.items || []);
    } catch (error) {
      renderStats([]);
      renderEmpty(error.message || '读取衣橱失败，请确认后端服务已启动。');
    }
  }

  async function deleteWardrobeItem(itemId) {
    if (!confirm('确定要删除这件衣服吗？')) return;

    try {
      const account = currentUser.account || '';
      const query = account ? `?user_account=${encodeURIComponent(account)}` : '';
      const response = await fetch(`${API_BASE}/wardrobe/items/${itemId}${query}`, {
        method: 'DELETE'
      });
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '删除失败');
      }
      loadWardrobeItems();
    } catch (error) {
      alert(error.message || '删除失败，请稍后重试。');
    }
  }

  loadWardrobeItems();
}());
