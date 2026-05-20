(function () {
  // 检查登录状态，当前阶段沿用前端本地演示账号。
  if (!localStorage.getItem("lookie_current_user")) {
    window.location.href = "login.html";
    return;
  }

  const API_BASE = window.TRYON_API_BASE || 'http://127.0.0.1:5000/api';

  let personImageFile = null;
  let clothImageFile = null;
  let selectedClothType = 'top';
  let pollingTimer = null;
  let currentTaskId = null;

  const personUpload = document.getElementById('personUpload');
  const personFile = document.getElementById('personFile');
  const personPreview = document.getElementById('personPreview');
  const clothUpload = document.getElementById('clothUpload');
  const clothFile = document.getElementById('clothFile');
  const clothPreview = document.getElementById('clothPreview');
  const generateBtn = document.getElementById('generateBtn');
  const resultArea = document.getElementById('resultArea');
  const resultImg = document.getElementById('resultImg');
  const resultNote = document.getElementById('resultNote');
  const downloadBtn = document.getElementById('downloadBtn');
  const retryBtn = document.getElementById('retryBtn');
  const clothTypeOptions = document.getElementById('clothTypeOptions');

  function getCurrentUserAccount() {
    try {
      const raw = localStorage.getItem('lookie_current_user');
      return raw ? JSON.parse(raw).account || '' : '';
    } catch (error) {
      return '';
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
    resultNote.innerHTML = `<div class="loading-spinner"></div> ${message}`;
  }

  function resetGenerateButton() {
    generateBtn.disabled = false;
    generateBtn.textContent = '✨ AI 生成试穿效果';
  }

  function setError(message) {
    resultArea.style.display = 'block';
    resultImg.style.display = 'none';
    downloadBtn.style.display = 'none';
    retryBtn.style.display = 'block';
    resultNote.textContent = message;
    resetGenerateButton();
  }

  async function readJson(response) {
    try {
      return await response.json();
    } catch (error) {
      return {};
    }
  }

  personUpload.addEventListener('click', () => personFile.click());
  personFile.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (readerEvent) => {
        personImageFile = file;
        personPreview.src = readerEvent.target.result;
        personPreview.style.display = 'block';
        personUpload.querySelector('div:first-child').innerHTML = '✅ 人物照片已上传';
      };
      reader.readAsDataURL(file);
    }
  });

  clothUpload.addEventListener('click', () => clothFile.click());
  clothFile.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (readerEvent) => {
        clothImageFile = file;
        clothPreview.src = readerEvent.target.result;
        clothPreview.style.display = 'block';
        clothUpload.querySelector('div:first-child').innerHTML = '👗 衣服照片已上传';
      };
      reader.readAsDataURL(file);
    }
  });

  clothTypeOptions.querySelectorAll('.type-option').forEach((btn) => {
    btn.addEventListener('click', () => {
      clothTypeOptions.querySelectorAll('.type-option').forEach((item) => {
        item.classList.remove('active');
      });
      btn.classList.add('active');
      selectedClothType = btn.dataset.type;
    });
  });

  async function pollTask(taskId) {
    try {
      const response = await fetch(`${API_BASE}/tryon/${taskId}`);
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '查询任务失败');
      }

      if (['PENDING', 'PRE-PROCESSING', 'RUNNING', 'POST-PROCESSING'].includes(data.status)) {
        setGenerating('AI 正在生成中，请稍候...');
        return true;
      }

      stopPolling();
      resetGenerateButton();

      if (data.status === 'SUCCEEDED') {
        resultArea.style.display = 'block';
        resultImg.src = data.result_source_url;
        resultImg.style.display = 'block';
        resultNote.textContent = '试穿效果已生成，结果图有效期有限，请及时下载到本地。';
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
    if (!personImageFile || !clothImageFile) {
      alert('请先上传人物照片和衣服照片！');
      return;
    }

    stopPolling();
    generateBtn.disabled = true;
    generateBtn.textContent = '生成中...';
    setGenerating('正在上传图片并创建试衣任务...');

    const formData = new FormData();
    formData.append('person_image', personImageFile);
    formData.append('garment_image', clothImageFile);
    formData.append('cloth_type', selectedClothType);
    formData.append('user_account', getCurrentUserAccount());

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
    personFile.value = '';
    clothFile.value = '';
    personPreview.style.display = 'none';
    clothPreview.style.display = 'none';
    personUpload.querySelector('div:first-child').innerHTML = '👤 点击上传人物照片';
    clothUpload.querySelector('div:first-child').innerHTML = '👚 点击上传衣服照片';
  });

  window.addEventListener('beforeunload', stopPolling);

  document.getElementById('exampleGuideBtn').addEventListener('click', () => {
    alert('上传建议：\n\n1. 人物照片尽量正面站立、全身或半身清晰。\n2. 衣服图片尽量主体完整、背景干净。\n3. 上衣选「上装」，裤子/半裙选「下装」，连衣裙选「连衣裙」。');
  });
}());
