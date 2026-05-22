# AI Match 前端项目

这里存放 AI Match 的原生多页前端代码。当前阶段不引入 Vue、React 或构建工具，先把页面和静态资源从仓库根目录整理到独立前端目录，便于后续继续演进。

## 目录结构

```text
frontend/
  index.html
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
    js/
      tryon-page.js
    images/
```

## 本地启动

```powershell
cd D:\Github\ai-match\frontend
python -m http.server 8000
```

浏览器打开：

```text
http://127.0.0.1:8000/pages/aiportrait.html
```

## 开发约定

- 页面文件统一放在 `frontend/pages/`。
- 公共脚本放在 `frontend/assets/js/`。
- 公共样式后续放在 `frontend/assets/css/`。
- 图片资源后续放在 `frontend/assets/images/`。
- API Key、OSS 密钥、百炼密钥不能写入前端。
- 当前页面仍保持原来的粉白圆角移动端风格。
- 首页入口按核心功能、辅助功能、实验功能分组。
- `history.html` 读取后端试衣任务历史，不再使用本地模拟历史。
