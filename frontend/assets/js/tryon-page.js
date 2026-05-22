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

  let personImageFile = null;
  let clothImageFile = null;
  let selectedClothType = 'top';
  let selectedWardrobeItemId = null;
  let pollingTimer = null;
  let currentTaskId = null;

  const personUpload = document.getElementById('personUpload');
  const personFile = document.getElementById('personFile');
  const personPreview = document.getElementById('personPreview');
  const personUploadTitle = document.getElementById('personUploadTitle');
  const clothUpload = document.getElementById('clothUpload');
  const clothFile = document.getElementById('clothFile');
  const clothPreview = document.getElementById('clothPreview');
  const clothUploadTitle = document.getElementById('clothUploadTitle');
  const wardrobeList = document.getElementById('wardrobeList');
  const generateBtn = document.getElementById('generateBtn');
  const resultArea = document.getElementById('resultArea');
  const resultImg = document.getElementById('resultImg');
  const resultNote = document.getElementById('resultNote');
  const downloadBtn = document.getElementById('downloadBtn');
  const retryBtn = document.getElementById('retryBtn');
  const clothTypeOptions = document.getElementById('clothTypeOptions');

  function getCurrentUser() {
    try {
      const raw = localStorage.getItem('lookie_current_user');
      return raw ? JSON.parse(raw) : {};
    } catch (error) {
      return {};
    }
  }

  function getCurrentUserAccount() {
    return getCurrentUser().account || '';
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

  function stopPolling() {
    if (pollingTimer) {
      clearInterval(pollingTimer);
      pollingTimer = null;
    }
  }

  function setGenerating(message) {
    resultArea.style.display = 'block';
    resultImg.style.display = 'none';
    resultImg.src = '';
    downloadBtn.style.display = 'none';
    retryBtn.style.display = 'none';
    resultNote.innerHTML = `<span class="loading-spinner"></span>${escapeHtml(message)}`;
  }

  function resetGenerateButton() {
    generateBtn.disabled = false;
    generateBtn.textContent = '✨ AI 生成试衣效果';
  }

  function setError(message) {
    resultArea.style.display = 'block';
    resultImg.style.display = 'none';
    downloadBtn.style.display = 'none';
    retryBtn.style.display = 'block';
    resultNote.textContent = message;
    resetGenerateButton();
  }

  function activateClothType(type) {
    selectedClothType = type;
    clothTypeOptions.querySelectorAll('.type-option').forEach((item) => {
      item.classList.toggle('active', item.dataset.type === type);
    });
  }

  function clearWardrobeSelection() {
    selectedWardrobeItemId = null;
    wardrobeList.querySelectorAll('.wardrobe-choice').forEach((item) => item.classList.remove('active'));
  }

  function renderWardrobeItems(items) {
    if (!items.length) {
      wardrobeList.innerHTML = `
        <div class="wardrobe-empty">
          衣橱里还没有单品。可以先去上传页保存衣服，再回来直接选择。
        </div>
      `;
      return;
    }

    wardrobeList.innerHTML = items.map((item) => `
      <button type="button" class="wardrobe-choice" data-id="${item.id}">
        <img class="wardrobe-thumb" src="${escapeHtml(item.image_oss_url)}" alt="${escapeHtml(item.item_name)}">
        <div class="wardrobe-choice-name">${escapeHtml(item.item_name)}</div>
        <div class="wardrobe-choice-meta">${TYPE_LABELS[item.category] || item.category}</div>
      </button>
    `).join('');

    wardrobeList.querySelectorAll('.wardrobe-choice').forEach((button) => {
      button.addEventListener('click', () => {
        const selectedItem = items.find((item) => String(item.id) === button.dataset.id);
        if (!selectedItem) return;

        selectedWardrobeItemId = selectedItem.id;
        clothImageFile = null;
        clothFile.value = '';
        wardrobeList.querySelectorAll('.wardrobe-choice').forEach((item) => item.classList.remove('active'));
        button.classList.add('active');
        clothPreview.src = selectedItem.image_oss_url;
        clothPreview.style.display = 'block';
        clothUploadTitle.textContent = `✅ 已选择衣橱单品：${selectedItem.item_name}`;
        activateClothType(selectedItem.category);
      });
    });
  }

  async function loadWardrobeItems() {
    const account = getCurrentUserAccount();
    const query = account ? `?user_account=${encodeURIComponent(account)}` : '';

    try {
      const response = await fetch(`${API_BASE}/wardrobe/items${query}`);
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '读取衣橱失败');
      }
      renderWardrobeItems(data.items || []);
    } catch (error) {
      wardrobeList.innerHTML = `
        <div class="wardrobe-empty">
          ${escapeHtml(error.message || '衣橱读取失败，请确认后端服务已启动。')}
        </div>
      `;
    }
  }

  personUpload.addEventListener('click', () => personFile.click());
  personFile.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (readerEvent) => {
      personImageFile = file;
      personPreview.src = readerEvent.target.result;
      personPreview.style.display = 'block';
      personUploadTitle.textContent = '✅ 人物照片已选择';
    };
    reader.readAsDataURL(file);
  });

  clothUpload.addEventListener('click', () => clothFile.click());
  clothFile.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (readerEvent) => {
      clothImageFile = file;
      clearWardrobeSelection();
      clothPreview.src = readerEvent.target.result;
      clothPreview.style.display = 'block';
      clothUploadTitle.textContent = '✅ 衣服照片已选择';
    };
    reader.readAsDataURL(file);
  });

  clothTypeOptions.querySelectorAll('.type-option').forEach((btn) => {
    btn.addEventListener('click', () => activateClothType(btn.dataset.type));
  });

  async function pollTask(taskId) {
    try {
      const response = await fetch(`${API_BASE}/tryon/${taskId}`);
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '查询任务失败');
      }

      if (['PENDING', 'PRE-PROCESSING', 'RUNNING', 'POST-PROCESSING'].includes(data.status)) {
        setGenerating('AI 正在生成中，请稍等...');
        return true;
      }

      stopPolling();
      resetGenerateButton();

      if (data.status === 'SUCCEEDED') {
        resultArea.style.display = 'block';
        resultImg.src = data.result_source_url;
        resultImg.style.display = 'block';
        resultNote.textContent = '试衣效果已生成。结果图会通过下载按钮保存到你的本地设备。';
        downloadBtn.href = `${API_BASE}/tryon/${taskId}/download`;
        downloadBtn.style.display = 'block';
        retryBtn.style.display = 'block';
        return false;
      }

      setError(data.error_message || '生成失败，请换一张更清晰的图片重试。');
      return false;
    } catch (error) {
      stopPolling();
      setError(error.message || '查询任务失败，请稍后重试。');
      return false;
    }
  }

  async function generateTryOn() {
    if (!personImageFile || (!clothImageFile && !selectedWardrobeItemId)) {
      alert('请先上传人物照片，并上传衣服照片或从衣橱选择一个单品。');
      return;
    }

    stopPolling();
    generateBtn.disabled = true;
    generateBtn.textContent = '生成中...';
    setGenerating('正在上传图片并创建试衣任务...');

    const formData = new FormData();
    formData.append('person_image', personImageFile);
    formData.append('cloth_type', selectedClothType);
    formData.append('user_account', getCurrentUserAccount());
    if (selectedWardrobeItemId) {
      formData.append('wardrobe_item_id', selectedWardrobeItemId);
    } else {
      formData.append('garment_image', clothImageFile);
    }

    try {
      const response = await fetch(`${API_BASE}/tryon`, {
        method: 'POST',
        body: formData
      });
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '创建试衣任务失败');
      }

      currentTaskId = data.task_id;
      const shouldContinue = await pollTask(currentTaskId);
      if (shouldContinue) {
        pollingTimer = setInterval(() => pollTask(currentTaskId), 5000);
      }
    } catch (error) {
      stopPolling();
      setError(error.message || '创建试衣任务失败，请稍后重试。');
    }
  }

  generateBtn.addEventListener('click', generateTryOn);

  retryBtn.addEventListener('click', () => {
    stopPolling();
    resultArea.style.display = 'none';
    resultImg.style.display = 'none';
    resultImg.src = '';
    resultNote.textContent = '';
    downloadBtn.style.display = 'none';
    currentTaskId = null;
    personImageFile = null;
    clothImageFile = null;
    selectedWardrobeItemId = null;
    personFile.value = '';
    clothFile.value = '';
    personPreview.style.display = 'none';
    clothPreview.style.display = 'none';
    personUploadTitle.textContent = '👤 点击上传人物照片';
    clothUploadTitle.textContent = '👚 点击上传衣服照片';
    clearWardrobeSelection();
  });

  window.addEventListener('beforeunload', stopPolling);

  document.getElementById('exampleGuideBtn').addEventListener('click', () => {
    alert('上传建议：\n\n1. 人物照片尽量正面站立，全身或半身清晰。\n2. 衣服图片尽量主体完整，背景干净。\n3. 上衣选“上装”，裤子或半裙选“下装”，连衣裙选“连衣裙”。');
  });

  loadWardrobeItems();
}());
