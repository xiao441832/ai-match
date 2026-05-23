(function () {
  if (!localStorage.getItem("lookie_current_user")) {
    window.location.href = "login.html";
    return;
  }

  const API_BASE = window.TRYON_API_BASE || 'http://127.0.0.1:5000/api';
  const currentUser = JSON.parse(localStorage.getItem("lookie_current_user"));
  const fileInput = document.getElementById('imageUpload');
  const previewArea = document.getElementById('previewArea');
  const msgDiv = document.getElementById('uploadMessage');
  const descInput = document.getElementById('descInput');
  const saveBtn = document.getElementById('saveWardrobeBtn');
  const triggerUploadBtn = document.getElementById('triggerUploadBtn');
  const categorySelect = document.getElementById('categorySelect');

  let selectedFile = null;
  let selectedCategory = 'top';
  let selectedTags = [];

  function setMessage(message, type) {
    const messageElement = document.createElement('div');
    messageElement.className = type === 'error'
      ? 'upload-message-text upload-message-text--error'
      : 'upload-message-text upload-message-text--info';
    messageElement.textContent = message;
    msgDiv.replaceChildren(messageElement);
  }

  function resetForm() {
    selectedFile = null;
    selectedTags = [];
    fileInput.value = '';
    descInput.value = '';
    previewArea.innerHTML = '🖼️ 点击上传图片<br>支持 JPG/PNG';
    saveBtn.style.display = 'none';
    document.querySelectorAll('.tag-option').forEach((item) => item.classList.remove('selected'));
  }

  async function readJson(response) {
    try {
      return await response.json();
    } catch (error) {
      return {};
    }
  }

  categorySelect.querySelectorAll('.category-option').forEach((option) => {
    option.addEventListener('click', () => {
      categorySelect.querySelectorAll('.category-option').forEach((item) => item.classList.remove('selected'));
      option.classList.add('selected');
      selectedCategory = option.dataset.category;
    });
  });

  document.querySelectorAll('.tag-option').forEach((tag) => {
    tag.addEventListener('click', () => {
      const tagValue = tag.getAttribute('data-tag');
      if (tag.classList.contains('selected')) {
        tag.classList.remove('selected');
        selectedTags = selectedTags.filter((item) => item !== tagValue);
      } else {
        tag.classList.add('selected');
        selectedTags.push(tagValue);
      }
    });
  });

  triggerUploadBtn.addEventListener('click', () => fileInput.click());
  previewArea.addEventListener('click', () => fileInput.click());

  fileInput.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (!file) return;

    selectedFile = file;
    const reader = new FileReader();
    reader.onload = (readerEvent) => {
      previewArea.innerHTML = `<img src="${readerEvent.target.result}" class="preview-image">`;
      setMessage('✅ 图片已选择，填写名称和类型后保存到衣橱', 'info');
      saveBtn.style.display = 'block';
    };
    reader.readAsDataURL(file);
  });

  saveBtn.addEventListener('click', async () => {
    if (!selectedFile) {
      setMessage('⚠️ 请先上传图片', 'error');
      return;
    }

    saveBtn.disabled = true;
    saveBtn.textContent = '保存中...';
    setMessage('正在上传到 OSS 并保存衣橱...', 'info');

    const formData = new FormData();
    formData.append('garment_image', selectedFile);
    formData.append('item_name', descInput.value.trim() || '未命名单品');
    formData.append('category', selectedCategory);
    formData.append('tags', JSON.stringify(selectedTags));
    formData.append('user_account', currentUser.account || '');

    try {
      const response = await fetch(`${API_BASE}/wardrobe/items`, {
        method: 'POST',
        body: formData
      });
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '保存衣橱失败');
      }

      msgDiv.innerHTML = '<div class="success-message">✅ 已保存到衣橱！可以去「我的衣橱」查看，也可以在试衣页直接选择。</div>';
      setTimeout(resetForm, 1200);
    } catch (error) {
      setMessage(error.message || '保存衣橱失败，请稍后重试。', 'error');
    } finally {
      saveBtn.disabled = false;
      saveBtn.textContent = '💾 保存到衣橱';
    }
  });
}());
