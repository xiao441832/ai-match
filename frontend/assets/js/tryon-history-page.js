(function () {
  if (!localStorage.getItem("lookie_current_user")) {
    window.location.href = "login.html";
    return;
  }

  const API_BASE = window.TRYON_API_BASE || 'http://127.0.0.1:5000/api';
  const historyList = document.getElementById('historyList');
  const refreshBtn = document.getElementById('refreshBtn');

  function getCurrentUserAccount() {
    try {
      const raw = localStorage.getItem('lookie_current_user');
      return raw ? JSON.parse(raw).account || '' : '';
    } catch (error) {
      return '';
    }
  }

  function clothTypeText(type) {
    const mapping = {
      top: '上装试衣',
      bottom: '下装试衣',
      dress: '连衣裙试衣'
    };
    return mapping[type] || 'AI 试衣';
  }

  function statusText(status) {
    const mapping = {
      PENDING: '排队中',
      'PRE-PROCESSING': '预处理中',
      RUNNING: '生成中',
      'POST-PROCESSING': '收尾中',
      SUCCEEDED: '已完成',
      FAILED: '失败'
    };
    return mapping[status] || status || '未知';
  }

  function formatTime(value) {
    if (!value) return '时间未知';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return '时间未知';
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  function renderEmpty() {
    historyList.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">👗</div>
        <div style="font-weight:800; color:#F25E7A; margin-bottom:8px;">还没有试衣记录</div>
        <div style="font-size:13px; line-height:1.6;">先去上传人物图和衣服图，生成一次 AI 试穿效果吧。</div>
        <a class="btn-pink" href="aiportrait.html" style="display:block; margin-top:18px;">开始第一次试衣</a>
      </div>
    `;
  }

  function renderError(message) {
    historyList.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠️</div>
        <div style="font-weight:800; color:#F25E7A; margin-bottom:8px;">读取失败</div>
        <div style="font-size:13px; line-height:1.6;">${message}</div>
      </div>
    `;
  }

  function renderCard(item) {
    const downloadHref = `${API_BASE}/tryon/${item.task_id}/download`;
    const imageHtml = item.status === 'SUCCEEDED' && item.result_source_url
      ? `<img class="result-img" src="${item.result_source_url}" alt="AI试衣结果">`
      : `<div class="status-note">${item.error_message || '任务还没有生成成功，稍后可以刷新查看最新状态。'}</div>`;

    const actionsHtml = item.status === 'SUCCEEDED' && item.result_source_url
      ? `<a class="btn-pink btn-outline" href="${downloadHref}" download>下载结果图</a>`
      : `<a class="btn-pink btn-outline" href="aiportrait.html">重新试衣</a>`;

    return `
      <article class="history-card">
        <div class="card-head">
          <div>
            <div class="cloth-type">${clothTypeText(item.cloth_type)}</div>
            <div class="task-time">${formatTime(item.created_at)}</div>
          </div>
          <div class="status-pill status-${item.status}">${statusText(item.status)}</div>
        </div>
        ${imageHtml}
        ${actionsHtml}
      </article>
    `;
  }

  async function readJson(response) {
    try {
      return await response.json();
    } catch (error) {
      return {};
    }
  }

  async function loadHistory() {
    historyList.innerHTML = '<div class="loading-card">正在读取试衣历史...</div>';
    const account = encodeURIComponent(getCurrentUserAccount());
    try {
      const response = await fetch(`${API_BASE}/tryon/history?user_account=${account}&limit=50`);
      const data = await readJson(response);
      if (!response.ok) {
        throw new Error(data.error || '后端服务暂时不可用');
      }

      const items = data.items || [];
      if (items.length === 0) {
        renderEmpty();
        return;
      }

      historyList.innerHTML = items.map(renderCard).join('');
    } catch (error) {
      renderError(error.message || '请确认 Flask 后端已经启动。');
    }
  }

  refreshBtn.addEventListener('click', loadHistory);
  loadHistory();
}());
