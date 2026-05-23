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
      base.css
      components.css
      pages/
        home.css
        tryon.css
        wardrobe.css
        upload.css
        history.css
        colortest.css
        login.css
    js/
      tryon-page.js
      tryon-history-page.js
      wardrobe-page.js
      wardrobe-upload-page.js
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
- 公共样式放在 `frontend/assets/css/`，页面样式放在 `frontend/assets/css/pages/`。
- 核心页面不再直接写 `<style>`，新增样式优先进入公共 CSS 或对应页面 CSS。
- 使用 `node frontend/scripts/check-frontend-structure.js` 检查核心页面和核心脚本模板是否残留内联样式。
- 图片资源后续放在 `frontend/assets/images/`。
- API Key、OSS 密钥、百炼密钥不能写入前端。
- 当前页面仍保持原来的粉白圆角移动端风格。
- 首页只保留 AI 虚拟试衣、我的衣橱、试衣历史、穿搭测试四个核心入口。
- `history.html` 读取后端试衣任务历史，不再使用本地模拟历史。
- `upload.html` 调用后端保存衣橱单品，图片由后端上传 OSS。
- `wardrobe.html` 读取后端衣橱列表，并支持删除当前用户单品。
- `aiportrait.html` 支持上传衣服图，也支持从衣橱直接选择单品试衣。
