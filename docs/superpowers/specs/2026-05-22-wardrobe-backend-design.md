# 衣橱后端接入设计

## 目标

把“我的衣橱”从前端静态演示升级为真实后端数据：用户上传衣服图片后，后端上传图片到 OSS 并保存衣橱记录到 SQLite；衣橱页读取后端列表；AI 试衣页可以直接选择衣橱单品作为服装图。

## 本轮范围

- 新增 `WardrobeItem` 数据模型。
- 新增衣橱 API：
  - `POST /api/wardrobe/items`
  - `GET /api/wardrobe/items`
  - `DELETE /api/wardrobe/items/{id}`
- 上传页保存衣服到后端衣橱。
- 衣橱页读取后端衣服列表、展示数量和分类统计。
- 试衣页支持从衣橱选择衣服，生成时传 `wardrobe_item_id`。
- `POST /api/tryon` 支持衣橱单品作为服装输入。

## 暂不做

- 不做真实后端登录。
- 不做复杂衣服识别模型。
- 不做批量上传。
- 不做社交圈子后端化。
- 不做收藏后端化。

## 数据模型

`wardrobe_items`

- `id`
- `user_account`
- `item_name`
- `category`: `top`、`bottom`、`dress`
- `image_oss_url`
- `tags_json`
- `created_at`
- `updated_at`

## API 约定

### 创建衣橱单品

```http
POST /api/wardrobe/items
```

表单字段：

- `garment_image`: 图片文件，必填。
- `item_name`: 单品名称，选填。
- `category`: `top`、`bottom`、`dress`，必填。
- `tags`: JSON 字符串数组，选填。
- `user_account`: 当前演示用户账号，选填。

### 查询衣橱单品

```http
GET /api/wardrobe/items?user_account=xxx
```

### 删除衣橱单品

```http
DELETE /api/wardrobe/items/{id}
```

## 试衣接口增强

`POST /api/tryon` 仍然支持 `garment_image` 上传，同时新增：

- `wardrobe_item_id`: 衣橱单品 ID。

当传入 `wardrobe_item_id` 时：

- 后端读取该衣橱单品的 `image_oss_url` 作为服装图。
- 如果前端没有传 `cloth_type`，后端使用衣橱单品的 `category`。
- 人物图仍然由用户上传并上传 OSS。

## 前端体验

- 上传页：选择图片、单品名称、服装类型、标签，点击保存到衣橱。
- 衣橱页：显示真实衣服卡片、分类统计、删除按钮。
- 试衣页：可从衣橱列表点选衣服，也可继续手动上传衣服。

## 验证

- 后端 TDD 覆盖衣橱创建、查询、删除。
- 后端 TDD 覆盖 `POST /api/tryon` 使用 `wardrobe_item_id`。
- 前端 JS 语法检查。
- Playwright 冒烟检查上传页、衣橱页、试衣页。
