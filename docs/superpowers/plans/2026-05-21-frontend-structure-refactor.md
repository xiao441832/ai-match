# 前端企业级目录重构 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将根目录散落的前端 HTML 页面迁移到 `frontend/`，并抽出 AI 试衣页脚本，让项目呈现清晰的前后端分层结构。

**Architecture:** 保留原生多页应用形态，所有页面放入 `frontend/pages/`，前端资源放入 `frontend/assets/`，后端仍在 `backend/`。`aiportrait.html` 只负责页面结构和样式，真实试衣交互迁移到 `frontend/assets/js/tryon-page.js`。

**Tech Stack:** HTML, CSS, JavaScript, Python Flask backend, Git/Gitee。

---

## 任务清单

- [ ] 创建 `frontend/pages/` 和 `frontend/assets/` 目录。
- [ ] 移动根目录 HTML 页面到 `frontend/pages/`。
- [ ] 从 `aiportrait.html` 抽取页面脚本到 `frontend/assets/js/tryon-page.js`。
- [ ] 更新 `aiportrait.html` 脚本引用。
- [ ] 新增 `frontend/README.md` 和资源目录说明。
- [ ] 新增 `frontend/index.html` 作为前端入口跳转页。
- [ ] 更新根目录 `README.md` 的目录结构和启动路径。
- [ ] 运行后端测试。
- [ ] 运行前端脚本语法检查。
- [ ] 用浏览器冒烟检查试衣页面。
- [ ] 中文提交并推送到 Gitee。
