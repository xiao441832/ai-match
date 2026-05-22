# 核心试衣闭环完善 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 完善首页功能入口和 AI 试衣历史页，让个人项目形成“生成试衣结果 -> 保存任务 -> 回看历史 -> 下载结果”的完整闭环。

**Architecture:** 后端在现有 `tryon_routes.py` 增加历史列表接口，复用 `TryonTask` 模型。前端保留原生多页结构，首页改分组入口，历史页改为独立 JS 驱动的后端数据页面。

**Tech Stack:** Flask, Flask-SQLAlchemy, SQLite, pytest, HTML, CSS, JavaScript。

---

## 任务清单

- [ ] 为试衣历史接口写失败测试。
- [ ] 扩展 `TryonTask.to_dict()` 输出时间字段。
- [ ] 实现 `GET /api/tryon/history`。
- [ ] 重写 `frontend/pages/history.html` 为试衣历史页。
- [ ] 新增 `frontend/assets/js/tryon-history-page.js`。
- [ ] 调整 `frontend/pages/index.html` 的 8 个入口分组。
- [ ] 更新 README 的当前功能说明。
- [ ] 运行后端测试和前端脚本语法检查。
- [ ] 用浏览器冒烟检查首页和历史页。
- [ ] 中文提交并推送。
