# 衣橱后端接入 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现后端衣橱数据，让上传页、衣橱页、试衣页形成“上传衣服 -> 衣橱管理 -> 选择衣服试穿”的闭环。

**Architecture:** 新增 `WardrobeItem` 模型和 `wardrobe_routes.py`。上传页通过 `wardrobe-upload-page.js` 调用后端保存衣服，衣橱页通过 `wardrobe-page.js` 展示后端列表，试衣页扩展 `tryon-page.js` 支持 `wardrobe_item_id`。

**Tech Stack:** Flask, Flask-SQLAlchemy, SQLite, OSS, pytest, HTML, CSS, JavaScript。

---

## 任务清单

- [x] 新增衣橱模型测试和路由测试。
- [x] 实现 `WardrobeItem` 模型。
- [x] 实现衣橱创建、查询、删除 API。
- [x] 扩展 `POST /api/tryon` 支持 `wardrobe_item_id`。
- [x] 改造上传页为保存衣橱单品。
- [x] 改造衣橱页读取真实衣橱数据。
- [x] 改造试衣页支持选择衣橱单品。
- [x] 更新 README。
- [x] 运行测试和浏览器冒烟检查。
- [ ] 中文提交并推送。
