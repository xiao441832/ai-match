# 前端企业级目录重构设计

## 目标

将当前散落在仓库根目录的静态 HTML 页面整理为更清晰的前后端分层结构。保留原生 HTML/CSS/JavaScript 多页应用形态，不引入 Vue、React 或构建工具，避免大范围重写影响当前 AI 试衣核心闭环。

## 范围

本次重构包含：

- 新增 `frontend/` 目录作为前端项目根目录。
- 将现有页面迁移到 `frontend/pages/`。
- 新增 `frontend/assets/` 存放前端静态资源。
- 将 `aiportrait.html` 中的真实试衣接口逻辑抽到独立 JS 文件。
- 保持页面间相对跳转继续可用。
- 更新根目录 README 和前端 README。
- 保留后端目录 `backend/` 不变。
- 推送到 Gitee。

本次重构不包含：

- 不引入 Vite、Vue、React 或 TypeScript。
- 不重写所有页面 CSS。
- 不把全部内联脚本一次性拆完。
- 不改造后端接口。
- 不接入真实后端登录。

## 目标目录结构

```text
ai-match/
  README.md
  backend/
  frontend/
    index.html
    README.md
    pages/
      index.html
      login.html
      aiportrait.html
      history.html
      wardrobe.html
      upload.html
      ai-match.html
      colortest.html
      hair.html
      photosearch.html
    assets/
      css/
        README.md
      js/
        tryon-page.js
      images/
        README.md
  docs/
```

## 前端路由约定

所有 HTML 页面仍放在同一个 `frontend/pages/` 目录下，因此原有页面跳转例如 `window.location.href='index.html'` 可以继续工作。

本地启动时建议从 `frontend/` 目录启动静态服务，这样页面可以正常访问 `assets/` 静态资源：

```powershell
cd D:\Github\ai-match\frontend
python -m http.server 8000
```

然后访问：

```text
http://127.0.0.1:8000/pages/aiportrait.html
```

## 试衣页脚本拆分

`aiportrait.html` 保留 HTML 结构和页面样式，将真实试衣 API 调用、文件选择、轮询和下载逻辑迁移到：

```text
frontend/assets/js/tryon-page.js
```

页面通过相对路径引用：

```html
<script src="../assets/js/tryon-page.js"></script>
```

## 验证策略

- 检查所有 HTML 页面迁移后仍存在。
- 检查 `aiportrait.html` 引用了 `../assets/js/tryon-page.js`。
- 使用 Node 对 `tryon-page.js` 做语法检查。
- 启动本地静态服务，用 Playwright 打开 `aiportrait.html` 做页面冒烟检查。
- 运行后端测试，确保后端未被破坏。

## 自检

- 目录不再把前端页面散放在仓库根目录。
- 保留原生多页低风险路径。
- 保留原有粉白移动端页面风格。
- API Key 仍只在后端 `.env`，前端不出现密钥。
- 当前范围聚焦目录重构，不混入框架迁移。
