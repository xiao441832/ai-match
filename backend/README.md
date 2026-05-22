# AI 虚拟试衣后端启动说明

## 1. 创建 Python 虚拟环境

```powershell
cd D:\Github\ai-match\backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

如果 PowerShell 禁止激活脚本，可以先执行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 2. 配置 SQLite 数据库

默认数据库文件是 `backend/instance/ai_match.sqlite3`，启动或初始化表结构时会自动创建目录和文件。如需自定义位置，在 `.env` 中修改 `SQLITE_DB_PATH`。

## 3. 配置后端环境变量

```powershell
copy .env.example .env
```

然后编辑 `.env`，填写：

- SQLite 数据库文件路径。
- OSS AccessKey、Endpoint、Bucket、公网访问域名。
- 百炼 API Key。

API Key 只能放在后端 `.env`，不要写进任何 HTML 或前端脚本。

## 4. 初始化数据库表

推荐使用 Flask-Migrate：

```powershell
flask --app run.py db init
flask --app run.py db migrate -m "创建试衣任务表"
flask --app run.py db upgrade
```

如果只是本地临时验证，也可以在 Python 中执行：

```powershell
python -c "from app import create_app; from app.extensions import db; app=create_app(); app.app_context().push(); db.create_all(); print('数据表已创建')"
```

## 5. 启动 Flask 后端

```powershell
python run.py
```

后端默认地址：

```text
http://127.0.0.1:5000
```

## 6. 启动前端静态页面

另开一个 PowerShell：

```powershell
cd D:\Github\ai-match\frontend
python -m http.server 8000
```

浏览器打开：

```text
http://127.0.0.1:8000/pages/aiportrait.html
```

## 7. 验证流程

1. 登录现有前端账号。
2. 打开 AI 写真虚拟试穿页。
3. 上传人物图片。
4. 上传衣服图片。
5. 选择上装、下装或连衣裙。
6. 点击生成。
7. 等待任务状态变为成功。
8. 查看结果图并点击下载保存到本地。
9. 打开 `http://127.0.0.1:8000/pages/history.html` 查看 AI 试衣历史。
10. 打开 `http://127.0.0.1:8000/pages/upload.html` 上传衣服到衣橱。
11. 打开 `http://127.0.0.1:8000/pages/wardrobe.html` 查看或删除衣橱单品。
12. 回到 AI 写真虚拟试穿页，可以直接从衣橱选择单品生成试衣效果。

生成结果图不会上传 OSS，也不会保存到后端目录。

## 8. 接口清单

- `POST /api/tryon`：创建试衣任务，支持上传 `garment_image` 或传入 `wardrobe_item_id`。
- `GET /api/tryon/{task_id}`：查询试衣任务状态。
- `GET /api/tryon/history?user_account=xxx&limit=30`：查询当前用户试衣历史。
- `GET /api/tryon/{task_id}/download`：下载成功任务的结果图到本地。
- `POST /api/wardrobe/items`：上传衣服图片到 OSS 并保存衣橱单品。
- `GET /api/wardrobe/items?user_account=xxx`：查询当前用户衣橱。
- `DELETE /api/wardrobe/items/{item_id}?user_account=xxx`：删除当前用户衣橱单品。
