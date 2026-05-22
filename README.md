# AI Match 智能虚拟试衣系统

AI Match 是一个粉白圆角移动端风格的 AI 穿搭前端项目，当前第一阶段已接入真实 AI 虚拟试衣流程：用户上传人物图和服装图，后端上传输入图到阿里云 OSS，再调用阿里云百炼 `aitryon-plus` 创建试衣任务，前端轮询任务状态并展示生成结果。

## 当前功能

- 粉白风格移动端页面。
- 本地演示登录和页面跳转。
- AI 虚拟试衣页 `aiportrait.html`。
- 支持上传人物图片。
- 支持上传衣服图片。
- 支持选择服装类型：上装、下装、连衣裙。
- 后端上传人物图和衣服图到阿里云 OSS。
- 后端调用阿里云百炼 `aitryon-plus` 创建异步任务。
- 前端每 5 秒查询任务状态。
- 任务成功后展示模型生成图。
- 结果图通过后端下载代理保存到用户本地。
- SQLite 保存试衣任务记录。
- 上传页已接入后端衣橱，衣服图片上传 OSS 后保存为衣橱单品。
- 我的衣橱页已接入后端列表和删除接口。
- AI 虚拟试衣页支持直接选择衣橱单品生成试衣效果。
- 首页核心入口已按核心功能、辅助功能、实验功能分组。
- AI 试衣历史页已接入后端任务记录。

## 技术栈

前端：

- HTML
- CSS
- JavaScript
- 移动端粉白圆角 UI 风格

后端：

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- SQLite
- 阿里云 OSS
- 阿里云百炼 `aitryon-plus`

## 目录结构

```text
ai-match/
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
      js/
        tryon-page.js
        tryon-history-page.js
        wardrobe-page.js
        wardrobe-upload-page.js
      images/
  backend/
    app/
      models/
      routes/
      services/
      utils/
    migrations/
    tests/
    .env.example
    README.md
    requirements.txt
    run.py
  docs/
    superpowers/
      plans/
      specs/
```

## 后端环境变量

复制环境变量示例：

```powershell
cd D:\Github\ai-match\backend
copy .env.example .env
```

然后在 `backend/.env` 中填写自己的配置：

```env
SQLITE_DB_PATH=instance/ai_match.sqlite3

OSS_ACCESS_KEY_ID=你的OSS AccessKey ID
OSS_ACCESS_KEY_SECRET=你的OSS AccessKey Secret
OSS_ENDPOINT=https://oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET=你的Bucket名称
OSS_REGION=cn-hangzhou
OSS_PUBLIC_BASE_URL=https://你的Bucket名称.oss-cn-hangzhou.aliyuncs.com

BAILIAN_API_KEY=你的百炼API Key
BAILIAN_TRYON_MODEL=aitryon-plus
```

注意：`backend/.env` 不能提交到代码仓库，API Key 只能放在后端。

## Windows 11 本地启动

### 1. 安装后端依赖

```powershell
cd D:\Github\ai-match\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. 确认 SQLite 数据库路径

默认数据库文件是 `backend/instance/ai_match.sqlite3`，启动或初始化表结构时会自动创建目录和文件。如需自定义位置，在 `backend/.env` 中修改 `SQLITE_DB_PATH`。

### 3. 初始化数据表

推荐使用迁移：

```powershell
flask --app run.py db init
flask --app run.py db migrate -m "创建试衣任务表"
flask --app run.py db upgrade
```

本地快速验证也可以执行：

```powershell
python -c "from app import create_app; from app.extensions import db; app=create_app(); app.app_context().push(); db.create_all(); print('数据表已创建')"
```

### 4. 启动后端

```powershell
cd D:\Github\ai-match\backend
.\.venv\Scripts\Activate.ps1
python run.py
```

后端地址：

```text
http://127.0.0.1:5000
```

### 5. 启动前端

另开一个 PowerShell：

```powershell
cd D:\Github\ai-match
cd frontend
python -m http.server 8000
```

浏览器打开：

```text
http://127.0.0.1:8000/pages/aiportrait.html
```

## 试衣接口

创建试衣任务：

```http
POST /api/tryon
```

表单字段：

- `person_image`：人物图片。
- `garment_image`：衣服图片；选择衣橱单品时不需要传。
- `wardrobe_item_id`：衣橱单品 ID；与 `garment_image` 二选一。
- `cloth_type`：服装类型，支持 `top`、`bottom`、`dress`。
- `user_account`：当前演示用户账号，可选。

查询任务：

```http
GET /api/tryon/{task_id}
```

查询试衣历史：

```http
GET /api/tryon/history?user_account=xxx&limit=30
```

下载结果图：

```http
GET /api/tryon/{task_id}/download
```

## 衣橱接口

创建衣橱单品：

```http
POST /api/wardrobe/items
```

表单字段：

- `garment_image`：衣服图片。
- `item_name`：单品名称。
- `category`：服装类型，支持 `top`、`bottom`、`dress`。
- `tags`：JSON 字符串数组，例如 `["通勤","粉白"]`。
- `user_account`：当前演示用户账号。

查询衣橱：

```http
GET /api/wardrobe/items?user_account=xxx
```

删除衣橱单品：

```http
DELETE /api/wardrobe/items/{item_id}?user_account=xxx
```

## 图片存储说明

- 人物图片上传到阿里云 OSS。
- 衣服图片上传到阿里云 OSS，包括手动试衣上传图和衣橱单品图。
- 模型生成结果图不上传 OSS。
- 模型生成结果图不保存到后端目录。
- 用户点击下载按钮后，结果图保存到用户本地。

## 运行测试

```powershell
cd D:\Github\ai-match\backend
python -m pytest -q
```

## 安全说明

- 不要把 `backend/.env` 提交到仓库。
- 不要把 OSS AccessKey 或百炼 API Key 写入前端。
- OSS 输入图片需要能被百炼公网访问。
- 生产环境建议增加真实登录、权限校验、上传大小限制、内容审核和访问频率限制。

## 当前阶段

当前是第一阶段核心功能版本，重点完成真实虚拟试衣闭环。后续可以继续扩展：

- 后端真实用户登录。
- 试衣历史页面接入数据库。
- 衣橱标签编辑和批量管理。
- 结果图转存 OSS。
- 用户额度和任务队列。
- 管理后台和内容审核。
