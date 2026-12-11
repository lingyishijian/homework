# 生物样本库管理系统（生物医学数据库实验 五~八）

基于 Flask + PostgreSQL(Psycopg 3) 的课程实验项目，覆盖实验五（项目骨架、数据建模与基础数据管理）、
实验六（业务功能页、查询统计与数据展示）、实验七（用户认证、角色权限与会话管理）、
实验八（网站部署与生产环境配置）。

## 一、功能一览

| 模块 | 功能 | 对应实验 |
|---|---|---|
| 首页 | 数据概览：供体/样本/用户总数、疾病类型分布、最近录入 | 6.1 |
| 供体管理 | 列表（筛选 + 分页）、详情、新增、编辑、删除（POST） | 5.7 / 6.6 |
| 样本管理 | 为供体添加样本（下拉框动态加载）、删除样本 | 6.2 |
| 查询统计 | 单表条件 / 多表连接 / 分组统计 / HAVING / 嵌套查询 + 图表 | 6.3 / 6.5 |
| 数据导出 | 查询结果导出 CSV（UTF-8 BOM + RFC 8187 中文文件名） | 6.4 |
| 数据看板 | 四张图（疾病分布 / 样本占比 / 年龄分布 / 月度趋势）+ 关键指标 | 6.5（扩展） |
| 交互增强 | 全局搜索、深色模式、数据质量提示、样本采集时间线、面包屑 | 扩展功能 |
| 认证授权 | 登录 / 登出 / 会话保持 / 三角色权限 / 用户管理 / 401、403 页 | 实验七 |
| 部署 | 开发模式、Waitress 生产模式、生产配置、启动脚本 | 实验八 |

## 二、目录结构

```
E:\flasks\
├── src\myflaskapp\            # 应用包（uv 的 src 布局）
│   ├── __init__.py            # create_app() 应用工厂
│   ├── config.py              # 开发 / 生产配置
│   ├── extensions.py          # db / migrate / csrf / login_manager
│   ├── models.py              # Donor / Sample / User
│   ├── forms.py               # Flask-WTF 表单与校验
│   ├── utils.py               # role_required 角色校验装饰器
│   ├── cli.py                 # init-admin / seed-demo / init-db
│   ├── main\ donor\ sample\ queries\ auth\   # 五个蓝图
│   ├── templates\             # Jinja2 模板（母版 + 各页面 + 错误页）
│   └── static\css\style.css   # 站点样式
├── migrations\                # Flask-Migrate 迁移脚本
├── tests\smoke_test.py        # 端到端冒烟测试（40 项断言）
├── tools\capture_screenshots.py  # Playwright 截取实验报告截图
├── tools\package_submission.ps1  # 一键打包提交（排除 .venv 与 .env）
├── tools\build_lab_reports.py    # 按指导书原文生成 4 份实验报告
├── docs\screenshots\          # 25 张运行截图（含深色模式与数据看板）
├── docs\实验五-实验报告.docx    # 实验报告（共 4 份，一一对应实验五~八）
├── docs\实验六-实验报告.docx
├── docs\实验七-实验报告.docx
├── docs\实验八-实验报告.docx
├── docs\检查应对手册-老师现场提问怎么答.docx   # 现场检查问答手册
├── db\demo.sqlite3            # 随项目提交的 SQLite 演示库（默认数据库，含演示数据）
├── db\class_flsak.sql         # PostgreSQL 实验库备份（结构 + 数据，可还原）
├── db\restore_postgres.ps1    # 用上面的备份还原 PostgreSQL 实验库
├── run.py                     # 启动入口（app / create_app）
├── start.bat                  # Windows 生产模式启动脚本
├── .env.example               # 环境变量模板（不含真实密码）
├── pyproject.toml / uv.lock   # uv 依赖管理
└── README.md                  # 本文档
```

## 三、环境要求

- 操作系统：Windows 10/11
- Python：3.12（本项目由 uv 管理）
- 数据库：**默认 SQLite（随项目提交，开箱即用）**；课程实验环境用 PostgreSQL 19（实验库 `class_flsak`）
- 浏览器：Chrome / Edge

> 只想跑起来看看：`uv sync` → `python run.py`，数据直接来自 `db/demo.sqlite3`，不需要装 PostgreSQL。

## 四、部署说明（从零开始）

### 1. 安装依赖

```powershell
cd E:\flasks
uv sync            # 按 uv.lock 创建/更新 .venv
```

等价的 pip 方式：

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install flask flask-sqlalchemy flask-migrate flask-wtf flask-login "psycopg[binary]" python-dotenv waitress
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入真实值（`.env` 已在 `.gitignore` 中）：

| 变量名 | 用途 | 示例 |
|---|---|---|
| `SECRET_KEY` | 会话签名密钥（生产必须改成随机长串） | `dev-key-2026-biomed` |
| `DATABASE_URL` | 数据库连接串；**留空则用 `db/demo.sqlite3`**。用 PostgreSQL 时必须以 `postgresql+psycopg://` 开头 | `postgresql+psycopg://postgres:密码@127.0.0.1:5432/class_flsak` |
| `FLASK_CONFIG` | 配置类：`development` / `production` | `development` |
| `ITEMS_PER_PAGE` | 列表分页每页条数 | `10` |

### 3. 准备数据库（三种方式，任选其一）

**方式 A：什么都不做（默认，推荐用于提交/演示）**

不设置 `DATABASE_URL` 时，应用直接使用随项目提交的 `db/demo.sqlite3`，
里面有 12 位供体、27 条样本、3 个账号，页面打开就有数据。

**方式 B：用自己的 PostgreSQL（课程实验环境）**

在 `.env` 里写 `DATABASE_URL=postgresql+psycopg://postgres:密码@127.0.0.1:5432/class_flsak`，然后建表 / 还原：

```powershell
# 已有备份时，直接还原本项目导出的实验库（结构 + 数据）
powershell -ExecutionPolicy Bypass -File db\restore_postgres.ps1

# 或者空库从头建
.venv\Scripts\python.exe -m flask --app run:create_app db upgrade
.venv\Scripts\python.exe -m flask --app run:create_app init-admin
.venv\Scripts\python.exe -m flask --app run:create_app seed-demo
```

**方式 C：换一个数据库文件**

`DATABASE_URL=sqlite:///E:/flasks/db/my.sqlite3`，再执行一次 `db upgrade` 与 `seed-demo` 即可。

修改模型后重新生成迁移：

```powershell
.venv\Scripts\python.exe -m flask --app run:create_app db migrate -m "描述本次变更"
.venv\Scripts\python.exe -m flask --app run:create_app db upgrade
```

### 4. 默认账号

| 用户名 | 密码 | 角色 | 权限 |
|---|---|---|---|
| admin | admin123 | 管理员 | 全部（含删除、用户管理） |
| technician | tech123 | 录入员 | 查看 + 新增/编辑 |
| viewer | viewer123 | 访客 | 仅查看 |

> 首次登录后请到「用户管理」页或数据库修改密码；生产环境务必替换默认密码。

### 5. 启动方式

开发模式（自带调试服务器，仅本机）：

```powershell
.venv\Scripts\python.exe run.py            # http://127.0.0.1:5000
```

生产模式（Waitress）：

```powershell
$env:FLASK_CONFIG = "production"
$env:SECRET_KEY = "生产环境随机密钥"
.venv\Scripts\waitress-serve.exe --host 127.0.0.1 --port 8080 --call run:create_app
# http://127.0.0.1:8080
```

或直接双击 `start.bat`（内部激活 `.venv`、设置 `FLASK_CONFIG=production` 后启动 Waitress）。

### 6. 注册为 Windows 服务（可选，NSSM）

```powershell
nssm install biomed_web
# Path:              E:\flasks\.venv\Scripts\waitress-serve.exe
# Startup directory: E:\flasks
# Arguments:         --host 127.0.0.1 --port 8080 --call run:create_app
# Environment:       FLASK_CONFIG=production; SECRET_KEY=...
nssm start biomed_web
```

### 7. 安全与运维要点

- 生产配置 `DEBUG = False`，异常只返回自定义错误页，不泄露堆栈；
- `SESSION_COOKIE_HTTPONLY = True`、`SESSION_COOKIE_SAMESITE = "Lax"`；上 HTTPS 后再开 `SESSION_COOKIE_SECURE`；
- 密码只存哈希（`werkzeug.security`，默认 scrypt），不存明文；
- `.env`、`start.bat` 中的密钥/密码不进版本库。

## 五、验证与截图

```powershell
# 端到端测试（请指向测试库，脚本会 drop_all）
$env:DATABASE_URL = "postgresql+psycopg://postgres:密码@127.0.0.1:5432/biomed_test"
.venv\Scripts\python.exe tests\smoke_test.py

# 截图（需先启动开发服务器，且已 uv add --group dev playwright）
.venv\Scripts\python.exe tools\capture_screenshots.py
```

## 六、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| `No module named 'flask_sqlalchemy'` | 依赖没装到当前解释器 | 确认使用 `.venv\Scripts\python.exe` 或先 `uv sync` |
| 迁移报 `ModuleNotFoundError: psycopg2` | 连接串漏了 `+psycopg` | 改成 `postgresql+psycopg://...` |
| `flask db` 命令不可用 | 未安装 Flask-Migrate 或未指定应用 | 用 `-m flask --app run:create_app` |
| 迁移脚本里没有新表 | 模型没被导入 | 在应用工厂中导入 `models` 后重新生成 |
| 端口 5000/8080 被占用 | 上一个进程未退出 | `netstat -ano | findstr :8080` 后结束进程，或换端口 |
| 数据库连接认证失败 | 密码/库名错、服务未启动 | 先用 pgAdmin/psql 验证连接串 |
| 页面样式全丢 | `static` 未正确注册 | 确认 `src\myflaskapp\static\css\style.css` 存在 |
| `waitress-serve` 找不到命令 | 未激活虚拟环境 | 用 `.venv\Scripts\waitress-serve.exe` 全路径 |
| 图表空白 | CDN 不可达 | 换用本地 Chart.js，或检查浏览器控制台 |

## 七、技术要点

- **应用工厂 + 蓝图**：`create_app()` 负责装配，`extensions.py` 只创建扩展对象，避免循环导入；
- **Psycopg 3 驱动**：SQLAlchemy 2.x 靠 `postgresql+psycopg://` 前缀识别，不写会被当成 psycopg2；
- **约束冲突处理**：`IntegrityError` → `db.session.rollback()` → 字段级错误 + flash 提示；
- **ORM 查询**：五个查询页全部用 `select()/join()/group_by()/having()/in_(subquery)` 构造，无 `text()`；
- **CSV 导出**：`filename*=UTF-8''`（RFC 8187）+ `utf-8-sig` BOM，Excel 打开中文不乱码；
- **权限双层**：路由层装饰器拦截 + 模板层隐藏按钮，两者都做；
- **分页**：`db.paginate()` + 非法页码兜底 + 翻页保留筛选参数。

## 八、数据与提交

### 1. 数据在哪里

实验库是 PostgreSQL 里的 `class_flsak`，**不在项目文件夹里**。为了让项目本身是"自带数据"的，
本项目在 `db/` 下同时放了两份可提交的数据：

| 文件 | 内容 | 用途 |
|---|---|---|
| `db/demo.sqlite3` | 12 位供体、27 条样本、3 个账号 | **默认数据库**，不装 PostgreSQL 也能直接运行 |
| `db/class_flsak.sql` | 与实验库完全一致的建表语句 + 数据（pg_dump 导出） | 还原 PostgreSQL 实验库用 |

两份数据都由 `flask seed-demo` 生成（12 位供体、27 条样本），账号由 `flask init-admin` 生成，
与实验报告里的截图数据一致。想重新生成：删掉 `db/demo.sqlite3`，再执行
`flask init-db`、`flask init-admin`、`flask seed-demo`。

### 2. 提交前打包

```powershell
powershell -ExecutionPolicy Bypass -File tools\package_submission.ps1
```

产物 `_submit\生物医学数据库实验-提交包.zip`（约 2 MB），包含源码、迁移、报告、截图、两份数据；
自动排除 `.venv`、`.env`（里面有本机数据库密码）、`__pycache__`、`.git`、`_submit`。

如果直接用 Git 提交，`.gitignore` 已经排除了 `.env` 和 `.venv`，`db/` 会被正常提交。

> 注意：`.env` 里有你本机的 PostgreSQL 密码，**不要**打包或上传；别人拿到项目时
> 复制一份 `.env.example` 改名 `.env` 按需填写即可，不填也能用 SQLite 跑起来。

### 3. 还原 PostgreSQL 实验库（可选）

```powershell
powershell -ExecutionPolicy Bypass -File db\restore_postgres.ps1
# 已有同名库、想清空重建：加 -Recreate
```

脚本会创建 `class_flsak`（不存在时）、导入 `class_flsak.sql`，并打印三张表的记录数。
