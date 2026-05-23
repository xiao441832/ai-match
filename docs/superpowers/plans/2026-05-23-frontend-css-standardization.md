# 前端 CSS 规范化 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将核心前端页面的内联 `<style>` 抽离到 `frontend/assets/css/`，让项目更接近标准原生多页前端结构。

**Architecture:** 保留原生 HTML 多页和现有业务 JS。新增公共 CSS 入口、组件样式、页面样式和结构检查脚本；核心页面只通过 `<link>` 引入样式。后端接口和核心业务脚本不变。

**Tech Stack:** HTML, CSS, JavaScript, Node.js syntax/structure checks.

---

## 文件结构

- Create: `frontend/assets/css/base.css`，全局重置、主题变量、字体和页面基础。
- Create: `frontend/assets/css/components.css`，公共底部导航、按钮、卡片、页头等组件。
- Create: `frontend/assets/css/pages/home.css`，首页独有样式。
- Create: `frontend/assets/css/pages/tryon.css`，AI 试衣页独有样式。
- Create: `frontend/assets/css/pages/wardrobe.css`，衣橱页独有样式。
- Create: `frontend/assets/css/pages/upload.css`，上传页独有样式。
- Create: `frontend/assets/css/pages/history.css`，历史页独有样式。
- Create: `frontend/assets/css/pages/colortest.css`，测试页独有样式。
- Create: `frontend/assets/css/pages/login.css`，登录页独有样式。
- Create: `frontend/scripts/check-frontend-structure.js`，检查核心页面不再包含 `<style>`，核心脚本模板不再残留 `style=`。
- Modify: `frontend/pages/index.html`，移除内联 `<style>`，引入公共和首页 CSS。
- Modify: `frontend/pages/aiportrait.html`，移除内联 `<style>`，引入公共和试衣 CSS。
- Modify: `frontend/pages/wardrobe.html`，移除内联 `<style>`，引入公共和衣橱 CSS。
- Modify: `frontend/pages/upload.html`，移除内联 `<style>`，引入公共和上传 CSS。
- Modify: `frontend/pages/history.html`，移除内联 `<style>`，引入公共和历史 CSS。
- Modify: `frontend/pages/colortest.html`，移除内联 `<style>`，引入公共和测试 CSS。
- Modify: `frontend/pages/login.html`，移除内联 `<style>`，引入公共和登录 CSS。
- Modify: `frontend/README.md`，更新 CSS 目录规范。

## 任务清单

- [x] 新增前端结构检查脚本，并确认当前内联 `<style>` 会导致检查失败。
- [x] 创建公共 CSS 文件，迁移全局变量和公共组件样式。
- [x] 迁移首页 CSS 到 `pages/home.css`。
- [x] 迁移试衣、衣橱、上传、历史、测试、登录页面 CSS 到页面样式文件。
- [x] 更新核心 HTML 页面 `<link>` 引用并移除 `<style>` 块。
- [x] 更新 `frontend/README.md` 的前端规范说明。
- [x] 运行结构检查、JS 语法检查和浏览器冒烟。
