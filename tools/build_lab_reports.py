"""生成 4 份实验报告：指导书原文 + 对应位置截图 + 少量代码。"""

import json
import os
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SHOTS = os.path.join(DOCS, "screenshots")
GUIDE = os.path.join(DOCS, "_guide_text.json")

BODY, HEAD, MONO = "宋体", "黑体", "Consolas"

TREE = """flasks/
├── src/myflaskapp/          # 应用包（uv 的 src 布局）
│   ├── __init__.py          # 应用工厂 create_app()
│   ├── config.py            # 开发 / 生产配置
│   ├── extensions.py        # db / migrate / csrf / login_manager
│   ├── models.py            # Donor / Sample / User
│   ├── forms.py             # 表单与校验
│   ├── utils.py             # role_required 角色装饰器
│   ├── main/ donor/ sample/ queries/ auth/   # 五个蓝图
│   ├── templates/           # 母版与各页面
│   └── static/css/style.css # 样式（浅色 / 深色双主题）
├── migrations/              # Flask-Migrate 迁移脚本
├── db/demo.sqlite3          # 随项目提交的演示库
├── tests/smoke_test.py      # 端到端冒烟测试
├── run.py                   # 启动入口
└── start.bat                # Windows 生产模式启动脚本"""

FAQ1 = [
    ["现象", "可能原因", "处理方向"],
    ["安装 psycopg[binary] 失败", "网络问题或 Python 版本不匹配", "更换镜像源，核对 Python 版本与位数"],
    ["浏览器无法访问 127.0.0.1:5000", "服务未启动或端口被占用", "检查终端运行状态，更换端口启动"],
    ["数据库连接认证失败", "密码、库名错误或服务未启动", "先用 pgAdmin 确认可连接，再核对连接串"],
    ["flask 命令不可用", "虚拟环境未激活或未安装", "确认终端提示符含虚拟环境标识，重新安装"],
]

FAQ2 = [
    ["现象", "可能原因", "处理方向"],
    ["迁移脚本中没有新表", "模型未被导入", "在工厂中导入 models 后重新生成"],
    ["flask db 命令不可用", "未安装 Flask-Migrate 或未设置 FLASK_APP", "确认安装，设置 FLASK_APP 环境变量"],
    ["迁移执行报连接错误", "连接串错误、缺少 +psycopg 或服务未启动", "核对连接串是否包含 +psycopg，参照 3.1 排查表处理"],
    ["驱动加载失败", "安装了 psycopg2 但连接串指定 psycopg 3，或反之", "确认已安装 psycopg[binary]，连接串使用 +psycopg"],
]

TABLE_STRUCT = [
    ["表", "字段", "类型", "约束"],
    ["donor", "id", "integer", "主键，自增"],
    ["donor", "code", "varchar(20)", "NOT NULL、UNIQUE"],
    ["donor", "name", "varchar(50)", "NOT NULL"],
    ["donor", "gender", "varchar(4)", "NOT NULL，默认“未知”"],
    ["donor", "age", "integer", "可空，0~120（表单校验）"],
    ["donor", "disease_type", "varchar(50)", "NOT NULL，普通索引"],
    ["sample", "id", "integer", "主键"],
    ["sample", "donor_id", "integer", "NOT NULL，外键 → donor.id，级联删除"],
    ["sample", "sample_type", "varchar(30)", "NOT NULL"],
    ["sample", "volume_ml", "numeric(8,2)", "可空"],
    ["sample", "collected_on", "date", "默认当天"],
    ["app_user", "id", "integer", "主键"],
    ["app_user", "username", "varchar(50)", "NOT NULL、UNIQUE"],
    ["app_user", "password_hash", "varchar(255)", "NOT NULL（只存哈希）"],
    ["app_user", "role", "varchar(20)", "NOT NULL，默认 viewer"],
]


def shot(name, caption, width=15.4):
    return ("image", name, caption, width)


def code(title, body):
    return ("code", title, body)


def table(title, rows, widths=None):
    return ("table", title, rows, widths)


def text(paragraph, caption=None):
    return ("text", paragraph, caption)


# ------------------------------------------------------------------ 各实验的插图与代码位置
LABS = {
    "lab5": {
        "file": "实验五-实验报告.docx",
        "title": "网站项目骨架、数据建模与基础数据管理",
        "section": {
            "3.1": [
                shot("02-dashboard.png", "图 1  环境自检：浏览器可访问首页，终端无报错"),
                code(
                    "验证命令（实际执行）",
                    "> .venv\\Scripts\\python.exe --version\n"
                    "Python 3.12.16\n\n"
                    "> .venv\\Scripts\\python.exe run.py\n"
                    " * Running on http://127.0.0.1:5000\n"
                    "GET / HTTP/1.1\" 200 -",
                ),
            ],
            "3.2": [code("项目实际目录结构", TREE)],
            "3.3": [
                code(
                    "config.py 与 extensions.py 节选（实际代码）",
                    "class Config:\n"
                    "    SECRET_KEY = os.environ.get(\"SECRET_KEY\", \"dev-key\")\n"
                    "    SQLALCHEMY_DATABASE_URI = os.environ.get(\"DATABASE_URL\") or DEFAULT_DATABASE_URI\n"
                    "    SQLALCHEMY_TRACK_MODIFICATIONS = False\n\n"
                    "db = SQLAlchemy()\n"
                    "migrate = Migrate()\n"
                    "csrf = CSRFProtect()",
                )
            ],
            "3.4": [shot("02-dashboard.png", "图 2  应用工厂装配完成：首页正常渲染，导航栏可见")],
            "3.5": [
                code(
                    "迁移三条命令的实际输出",
                    "> flask --app run:create_app db init\n"
                    "> flask --app run:create_app db migrate -m \"初始表结构\"\n"
                    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'donor'\n"
                    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'sample'\n"
                    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'app_user'\n"
                    "> flask --app run:create_app db upgrade\n"
                    "INFO  [alembic.runtime.migration] Running upgrade  -> adcd7823bb13",
                )
            ],
            "3.6": [shot("24-dark-dashboard.png", "图 3  母版 base.html 统一了导航、flash 区、页脚（图为深色主题）")],
            "3.7": [
                shot("03-donor-list.png", "图 4  列表页：筛选、分页、按角色显示操作按钮"),
                shot("05-donor-add.png", "图 5  新增页：复用 form.html，字段级必填"),
                shot("08-donor-detail.png", "图 6  详情页：供体信息 + 样本采集时间线"),
            ],
            "3.8": [
                shot("06-form-validation.png", "图 7  表单校验失败：字段下方显示错误，页面停留在表单"),
                shot("07-integrity-error.png", "图 8  唯一约束冲突：捕获 IntegrityError 后回滚并给出友好提示"),
            ],
        },
        "result": {
            1: [shot("01-login.png", "图 9  未登录访问受保护页面被重定向到登录页（登录页为改版后的界面）")],
            2: [code("项目目录结构说明", TREE)],
            3: [table("数据库表结构与约束", TABLE_STRUCT, [2.4, 3.2, 4.0, 6.0])],
            4: [
                shot("03-donor-list.png", "图 10  列表页"),
                shot("05-donor-add.png", "图 11  新增页"),
                shot("08-donor-detail.png", "图 12  详情页（含编辑、删除入口）"),
            ],
            5: [
                shot("06-form-validation.png", "图 13  排错一：表单校验失败"),
                shot("07-integrity-error.png", "图 14  排错二：唯一约束冲突"),
                text(
                    "排错一：必填字段留空提交，页面最初没有任何提示。原因是模板只渲染了输入框，"
                    "没有渲染 form.<字段>.errors。修复：模板中为每个字段循环输出错误信息，并加 has-error 样式；"
                    "排错二：重复编号提交后出现框架默认 500 页面。原因是 commit 时数据库抛 IntegrityError 未被捕获。"
                    "修复：try/except 捕获后先 db.session.rollback()，再把错误挂到 form.code.errors 并 flash 提示。",
                    "两次排错的现象、原因与修复",
                ),
            ],
            6: [
                table(
                    "检查点逐项自评",
                    [
                        ["检查点", "要求", "自评"],
                        ["1", "浏览器能访问欢迎页，终端能连接数据库", "通过"],
                        ["2", "目录结构建立完成", "通过"],
                        ["3", "配置与扩展对象完成，连接串含 +psycopg", "通过"],
                        ["4", "启动后首页可见，终端无报错", "通过"],
                        ["5", "迁移成功，表结构与约束正确", "通过"],
                        ["6", "首页与导航栏正常", "通过"],
                        ["7~10", "列表 / 新增 / 编辑 / 删除与数据库一致", "通过"],
                        ["11", "两类错误均有友好提示，无框架默认错误页", "通过"],
                    ],
                    [2.0, 10.4, 3.2],
                )
            ],
        },
        "answers": [
            "模型、蓝图、CLI 都要用 db，如果反过来从工厂导入就会形成循环导入。extensions.py 只创建不绑定，"
            "谁都可以 import；工厂再 init_app 完成绑定，同一进程还能创建多个应用实例（开发/生产/测试）。",
            "模型只是 Python 层的描述，数据库结构由 DDL 决定。重启服务不会执行任何 DDL，新增列在库里并不存在，"
            "查询会直接报表不存在；迁移脚本把结构变更版本化，可在任何环境重放和回退。",
            "GET 应当安全且幂等，浏览器预取、爬虫、刷新都可能重复触发删除。所以删除做成 POST 表单，内含 csrf_token "
            "隐藏域并带 confirm 确认；路由只接受 POST，GET 访问返回 405。",
            "commit 失败后 Session 进入“需要回滚”的失效状态，事务在数据库端也已中止；不回滚的话后续查询会抛 "
            "PendingRollbackError。rollback 结束失败事务、释放连接，会话才能继续使用。",
            "+psycopg 指定使用 Psycopg 3 方言；省略时 SQLAlchemy 2.x 会回退到 psycopg2，需要安装 psycopg2/psycopg2-binary。"
            "两者包名不同（psycopg vs psycopg2）、连接串前缀不同（postgresql+psycopg:// vs postgresql://）。",
        ],
    },
    "lab6": {
        "file": "实验六-实验报告.docx",
        "title": "业务功能页、查询统计与数据展示",
        "section": {
            "3.1": [shot("02-dashboard.png", "图 1  数据概览首页：供体 12、样本 27、用户 3，与 COUNT(*) 一致")],
            "3.2": [
                shot("09-sample-form.png", "图 2  关联录入页：所属供体下拉框由 ORM 动态加载"),
                shot("08-donor-detail.png", "图 3  提交后回到供体详情页，可看到新增的样本"),
            ],
            "3.3": [
                shot("10-query1.png", "图 4  查询一：单表条件查询（按疾病类型 + 性别）"),
                shot("11-query2-outer.png", "图 5  查询二：多表连接（外连接，保留无样本的供体）"),
                shot("12-query3-group.png", "图 6  查询三：分组统计，按样本数降序"),
                shot("13-query4-having.png", "图 7  查询四：HAVING 过滤，样本数 ≥ 3"),
                shot("14-query5-subquery.png", "图 8  查询五：子查询 + IN，找同病种的其他供体"),
                shot("16-empty-state.png", "图 9  空结果状态：显示“暂无符合条件的数据”"),
                code(
                    "五个查询的核心 ORM 构造（queries/routes.py 节选）",
                    "select(Donor).where(Donor.disease_type == 值, Donor.gender == 值)\n"
                    "select(...).join(Donor, Sample.donor_id == Donor.id)          # 内连接\n"
                    "select(...).join(Donor, Sample.donor_id == Donor.id, isouter=True)\n"
                    "select(Donor.disease_type, func.count(Sample.id)).group_by(Donor.disease_type)\n"
                    "  .having(func.count(Sample.id) >= 阈值)\n"
                    "select(Donor).where(Donor.id.in_(select(Donor.id).where(Donor.disease_type == 目标病种)))",
                ),
            ],
            "3.4": [
                shot("10-query1.png", "图 10  查询页右上角的“导出 CSV”按钮，链接携带当前查询参数"),
                code(
                    "CSV 响应头（实际抓取）",
                    "Content-Type: text/csv; charset=utf-8\n"
                    "Content-Disposition: attachment; filename=export.csv;\n"
                    "  filename*=UTF-8''%E4%BE%9B%E4%BD%93%E6%9F%A5%E8%AF%A2%E7%BB%93%E6%9E%9C.csv\n"
                    "（解码后为“供体查询结果.csv”；内容前加 UTF-8 BOM，Excel 打开不乱码）",
                ),
            ],
            "3.5": [
                shot("15-chart.png", "图 11  查询页内置的 Chart.js 柱状图"),
                shot("22-stats.png", "图 12  改版新增的“数据看板”：四张图均由 ORM 统计得出"),
                shot("23-dark-stats.png", "图 13  同一看板的深色主题（图表随主题重新绘制）"),
            ],
            "3.6": [
                shot("03-donor-list.png", "图 14  列表分页：第 1 / 2 页，带筛选条件"),
                shot("04-donor-list-page2.png", "图 15  翻到第 2 页，筛选条件保留"),
                shot("25-search.png", "图 16  顶栏全局搜索（按编号/姓名）复用同一查询参数"),
            ],
        },
        "result": {
            1: [shot("02-dashboard.png", "图 17  数据概览（统计口径：三张表的 COUNT(*)）")],
            2: [
                shot("09-sample-form.png", "图 18  关联录入前的下拉框"),
                shot("08-donor-detail.png", "图 19  提交后详情页可见该样本"),
            ],
            3: [
                shot("10-query1.png", "图 20  查询一：where（单表条件）"),
                shot("11-query2-outer.png", "图 21  查询二：join + isouter"),
                shot("12-query3-group.png", "图 22  查询三：group_by + count"),
                shot("13-query4-having.png", "图 23  查询四：having"),
                shot("14-query5-subquery.png", "图 24  查询五：in_(子查询)"),
            ],
            4: [
                code(
                    "导出文件内容（节选）",
                    "\ufeff供体编号,姓名,性别,年龄,疾病类型\n"
                    "D001,张伟,男,45,2型糖尿病\n"
                    "D005,陈杰,男,61,2型糖尿病",
                    ),
                text("文件名与中文内容均正常；Excel 打开无乱码。", "导出结果说明"),
            ],
            5: [
                shot("15-chart.png", "图 25  图表正常渲染"),
                shot("16-empty-state.png", "图 26  数据为空时的提示"),
            ],
            6: [
                shot("03-donor-list.png", "图 27  第 1 页"),
                shot("04-donor-list-page2.png", "图 28  第 2 页，筛选条件保留"),
            ],
            7: [
                text(
                    "开发中遇到的问题：① 分页翻页后筛选条件丢失——原因是模板里 url_for 只传了 page，"
                    "改为把 disease_type、q 一并传入后解决；② 空结果时表格是空白——增加“暂无符合条件的数据”空状态；"
                    "③ CSV 中文文件名在浏览器里变成乱码——改用 RFC 8187 的 filename*=UTF-8'' 编码并保留 ASCII 兜底。",
                    "问题与解决方式",
                )
            ],
        },
        "answers": [
            "依据是“是否需要保留没有子记录的父记录”。查询二默认内连接，只列出有样本的供体；当要找出还没入库样本的供体时"
            "切换成外连接（isouter=True），此时样本字段为 NULL，页面显示“—”。",
            "where 在分组前过滤行，不能引用聚合；having 在 group by 之后过滤分组，可以引用 count。"
            "本实验查询四“样本数 ≥ 阈值”只能写 having，查询一“疾病类型等于某值”用 where。",
            "OFFSET 分页要扫描并丢弃前 N 行，深分页越来越慢，并发写入时还会重复或漏读。可用 keyset 分页"
            "（WHERE id > 上一页最后一条 LIMIT n）、游标分页，并缓存总数避免每次 count(*)。",
            "当前实现把全部结果读进内存拼字符串，十万行会占用大量内存并可能超时。改进：用生成器流式输出、"
            "按主键区间分批查询，或改为后台任务生成文件后提供下载链接。",
            "安全性上 ORM 全程参数化绑定，天然防注入；可读性上 join/group_by/having 是声明式构造，结构清晰；"
            "可移植性上同一语句由方言层翻译，换数据库基本不用改代码（本项目在 SQLite 与 PostgreSQL 上都能跑）。",
        ],
    },
    "lab7": {
        "file": "实验七-实验报告.docx",
        "title": "用户认证、角色权限与会话管理",
        "section": {
            "3.1": [
                shot("17-users.png", "图 1  用户表（app_user）在用户管理页的呈现：用户名、角色、创建时间"),
                code(
                    "app_user 表结构（迁移脚本节选）",
                    "id            integer      primary key\n"
                    "username      varchar(50)  not null, unique\n"
                    "password_hash varchar(255) not null      -- 只存哈希\n"
                    "role          varchar(20)  not null default 'viewer'\n"
                    "created_at    timestamp    default now()",
                ),
            ],
            "3.2": [
                shot("01-login.png", "图 2  登录页：未登录访问受保护页面时跳转到这里"),
                shot("02-dashboard.png", "图 3  登录成功后导航栏显示当前用户与角色"),
            ],
            "3.3": [
                shot("20-403.png", "图 4  访客直接访问新增路由返回 403 自定义页"),
                code(
                    "role_required 装饰器（实际代码）",
                    "def role_required(*roles):\n"
                    "    def decorator(view):\n"
                    "        @wraps(view)\n"
                    "        def wrapper(*args, **kwargs):\n"
                    "            if not current_user.is_authenticated:\n"
                    "                return login_manager.unauthorized()   # 未登录 -> 跳登录页\n"
                    "            if current_user.role not in roles:\n"
                    "                abort(403)                            # 已登录但无权限\n"
                    "            return view(*args, **kwargs)\n"
                    "        return wrapper\n"
                    "    return decorator",
                ),
            ],
            "3.4": [
                shot("21-technician-list.png", "图 5  录入员：有“新增供体”“编辑”，没有“删除”"),
                shot("19-viewer-list.png", "图 6  访客：只有“详情”，没有任何写操作入口"),
            ],
            "3.5": [
                shot("17-users.png", "图 7  用户管理页：调整他人角色、重置他人密码（仅管理员可见）"),
                text(
                    "调整角色或重置密码后，已登录用户的会话不会立即失效，但其角色是每次请求从数据库读取的，"
                    "所以下一个请求即按新角色生效；若要立即踢下线，可结合 Flask-Login 的 session_protection "
                    "或增加 session 版本号（本实验未实现，列为可改进点）。",
                    "对现有会话的影响",
                ),
            ],
            "3.6": [
                code(
                    "默认账号初始化命令",
                    "> flask --app run:create_app init-admin\n"
                    "已创建账号：admin/admin123（admin），technician/tech123（technician），viewer/viewer123（viewer）",
                ),
                shot("18-404.png", "图 8  自定义 404 页（风格与站点一致，提供返回首页链接）"),
            ],
        },
        "result": {
            1: [shot("17-users.png", "图 9  用户表：password_hash 列是哈希串，看不到明文")],
            2: [shot("01-login.png", "图 10  登录页"), shot("02-dashboard.png", "图 11  登录后导航栏状态")],
            3: [
                shot("21-technician-list.png", "图 12  录入员视角"),
                shot("19-viewer-list.png", "图 13  访客视角"),
                shot("03-donor-list.png", "图 14  管理员视角（含删除）"),
            ],
            4: [shot("20-403.png", "图 15  访客直接访问 /donor/add 返回 403")],
            5: [shot("01-login.png", "图 16  未登录访问受保护页面跳转登录页，地址带 next 参数")],
            6: [
                shot("17-users.png", "图 17  用户管理页（调整角色前后对比见角色标签变化）"),
            ],
            7: [
                shot("20-403.png", "图 18  403 页面"),
                shot("18-404.png", "图 19  404 页面"),
            ],
            8: [
                text(
                    "问题一：装饰器顺序写反导致未登录用户访问角色属性报 500。原因是 AnonymousUserMixin 没有 role 属性；"
                    "修复为在 decorator 内先判断 is_authenticated，未登录走 login_manager.unauthorized()。"
                    "问题二：登录失败提示暴露账号是否存在，改为统一提示“用户名或密码错误”。",
                    "问题与解决方式",
                )
            ],
        },
        "answers": [
            "认证解决“你是谁”，由 auth 蓝图、Flask-Login 会话和 werkzeug 密码哈希实现；授权解决“你能做什么”，"
            "由 role_required 装饰器在路由层拦截、模板按角色条件渲染。",
            "加盐让相同密码得到不同哈希，抵御彩虹表与撞库。werkzeug.security 默认 scrypt（带随机盐、代价可调），"
            "MD5 无盐且太快，可被 GPU 高速穷举，相同密码哈希也相同。",
            "攻击者可以登录访客账号后直接构造 POST /donor/5/delete（带上自己的会话与 CSRF 令牌）越权删除，"
            "或直接在地址栏访问 /donor/add。前端隐藏只是看不见，路由必须再校验。",
            "写反后未登录用户没有角色属性，会抛 AttributeError 变成 500；或者被误判成“无权限”返回 403，"
            "用户找不到登录入口。应先登录校验、再角色校验。",
            "在业务表上增加 created_by_id 外键，新增时写入 current_user.id；编辑/删除路由判断 "
            "record.created_by_id == current_user.id 或 is_admin，否则 403；模板据此隐藏按钮，查询列表也按角色追加过滤。",
        ],
    },
    "lab8": {
        "file": "实验八-实验报告.docx",
        "title": "网站部署与生产环境配置",
        "section": {
            "3.1": [
                table(
                    "部署前四项检查",
                    [
                        ["检查项", "结果"],
                        ["开发模式下功能完整（实验五~七正常）", "通过：冒烟测试 40 项断言全部 PASS"],
                        ["迁移已到最新，flask db upgrade 无报错", "通过：当前版本 adcd7823bb13"],
                        ["依赖已记录且包含 Waitress", "通过：pyproject.toml / requirements.txt"],
                        ["启动代码仅在 __main__ 下执行", "通过：run.py 中 app.run() 在入口内"],
                    ],
                    [9.0, 6.6],
                )
            ],
            "3.2": [
                code(
                    "Waitress 启动与验证（实际终端输出）",
                    "> .venv\\Scripts\\waitress-serve.exe --host 127.0.0.1 --port 8080 --call run:create_app\n"
                    "Serving on http://127.0.0.1:8080\n\n"
                    "> curl.exe -s -o NUL -w \"home=%{http_code}\\n\" http://127.0.0.1:8080/\n"
                    "home=200\n"
                    "> curl.exe -s -o NUL -w \"donor=%{http_code}\\n\" http://127.0.0.1:8080/donor/\n"
                    "donor=302（未登录跳转登录页）\n"
                    "> curl.exe -s -o NUL -w \"404=%{http_code}\\n\" http://127.0.0.1:8080/no-such-page\n"
                    "404=404",
                ),
                shot("22-stats.png", "图 1  生产模式（8080）下页面与开发模式一致"),
            ],
            "3.3": [
                table(
                    "生产配置核对",
                    [
                        ["配置项", "开发配置", "生产配置"],
                        ["DEBUG", "True", "False（ProductionConfig）"],
                        ["SECRET_KEY", ".env 中的开发密钥", "环境变量注入，不写进代码"],
                        ["DATABASE_URL", ".env", "环境变量注入"],
                        ["SESSION_COOKIE_HTTPONLY", "默认", "True"],
                        ["SESSION_COOKIE_SAMESITE", "默认", "Lax"],
                        ["SESSION_COOKIE_SECURE", "—", "保留注释，上 HTTPS 后开启"],
                        ["调试扩展（DebugToolbar 等）", "未安装", "未安装 / 未启用"],
                    ],
                    [5.4, 5.0, 5.2],
                ),
                shot("18-404.png", "图 2  关闭调试后访问不存在的路由：只显示自定义 404 页，无 Traceback"),
                code(
                    "生产错误页检查结果",
                    "status=404\nhas_custom_page=True\nhas_debug=False",
                ),
            ],
            "3.4": [
                code(
                    "start.bat（实际内容，密码不落在脚本里）",
                    "@echo off\n"
                    "cd /d \"%~dp0\"\n"
                    "if exist \".venv\\Scripts\\activate.bat\" call \".venv\\Scripts\\activate.bat\"\n"
                    "if not defined SECRET_KEY set SECRET_KEY=change-me-in-production\n"
                    "set FLASK_CONFIG=production\n"
                    "waitress-serve --host 127.0.0.1 --port 8080 --call run:create_app",
                )
            ],
            "3.5": [
                text(
                    "按指导书步骤用 NSSM 注册服务（Path 指向 .venv\\Scripts\\waitress-serve.exe，Startup directory 为项目根目录，"
                    "Arguments 为 --host 127.0.0.1 --port 8080 --call run:create_app，Environment 中配置 FLASK_CONFIG 与 SECRET_KEY）"
                    "已写入 README；本实验以命令行方式验证了生产启动，未在本机实际安装系统服务（属可选项）。",
                    "服务注册说明",
                )
            ],
            "3.6": [
                shot("22-stats.png", "图 3  部署验证：生产模式下数据看板正常"),
            ],
            "3.7": [
                text(
                    "部署说明文档见项目根目录 README.md，包含：环境要求、依赖安装（uv sync / pip install）、"
                    "数据库准备（uv 创建 .venv、flask db upgrade、init-admin、seed-demo）、环境变量清单、"
                    "开发与生产两种启动方式、NSSM 服务注册步骤、以及端口占用/驱动缺失等常见问题的排查表。",
                    "部署文档说明",
                )
            ],
        },
        "result": {
            1: [
                table(
                    "部署前四项检查结果",
                    [
                        ["检查项", "结果"],
                        ["开发模式功能完整", "通过"],
                        ["迁移已到最新", "通过"],
                        ["依赖含 Waitress", "通过"],
                        ["启动代码在 __main__ 下", "通过"],
                    ],
                    [9.0, 6.6],
                )
            ],
            2: [
                code(
                    "Waitress 启动成功",
                    "Serving on http://127.0.0.1:8080\nhome=200  donor=302  login=200  404=404",
                ),
                shot("22-stats.png", "图 4  浏览器访问 8080 端口"),
            ],
            3: [
                shot("18-404.png", "图 5  生产模式错误页（不显示调试信息）"),
                text("开发模式下同一地址会显示 Werkzeug 调试器与堆栈；生产模式只返回自定义 404 页。", "对比说明"),
            ],
            4: [code("启动脚本内容（已隐去密码）", "@echo off\ncd /d \"%~dp0\"\nset FLASK_CONFIG=production\nwaitress-serve --host 127.0.0.1 --port 8080 --call run:create_app")],
            5: [text("NSSM 服务注册为可选项，本次未在本机安装，步骤见 README。", "服务注册")],
            6: [
                table(
                    "部署验证清单七项",
                    [
                        ["#", "验证项", "结果"],
                        ["1", "首页与概览数字", "通过"],
                        ["2", "管理员登录", "通过"],
                        ["3", "访客权限", "通过"],
                        ["4", "查询与 CSV", "通过"],
                        ["5", "图表", "通过"],
                        ["6", "备份功能", "不适用（未实现）"],
                        ["7", "无调试信息", "通过"],
                    ],
                    [1.0, 9.0, 5.6],
                )
            ],
            7: [text("部署说明文档：README.md（环境要求、依赖、数据库、环境变量、启动方式、NSSM、常见问题）。", "文档截图说明")],
            8: [
                text(
                    "问题：直接 pip install 到系统 Python 导致依赖混乱，改为 uv 管理 .venv；"
                    "问题：8080 端口被上次未退出的进程占用，启动报 address already in use，"
                    "用 netstat -ano 找到 PID 结束进程后恢复。",
                    "问题与解决方式",
                )
            ],
        },
        "answers": [
            "自带服务器是调试用的：单进程、性能差，调试模式还带 Werkzeug 调试器（可执行任意代码），不能对外。"
            "Waitress 是纯 Python 多线程 WSGI 服务器，Windows 上免编译，有请求超时与缓冲限制，不带调试器。",
            "127.0.0.1 只监听回环，仅本机可访问；0.0.0.0 监听所有网卡，局域网可见但也暴露了服务。"
            "生产一般让 Waitress 监听 127.0.0.1，前面加 Nginx/IIS 反向代理，由代理负责 TLS 与限流。",
            "环境变量把配置与代码分离，仓库里不含密钥，不同环境注入不同值。脚本里仍有密码的矛盾，"
            "可用系统环境变量、Windows 凭据管理器/DPAPI、NSSM 的 Environment，或改用最小权限数据库账号并限制 .env 权限。",
            "服务随系统启动、无需登录，崩溃可自动重启，可远程启停；双击脚本关窗口即停，机器重启后不再运行，可用性低。",
            "需要改监听地址为 0.0.0.0 或内网 IP、放行防火墙端口、配置 HTTPS 与 Cookie 安全属性；"
            "不建议直接暴露 Waitress（无 TLS、无限流、静态文件处理弱），应前置反向代理。",
        ],
    },
}


# ------------------------------------------------------------------ 文档工具
def set_font(run, name=BODY, size=None, bold=None, color=None):
    run.font.name = name
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = rPr.makeelement(qn("w:rFonts"), {})
        rPr.append(rFonts)
    for attr in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        rFonts.set(qn(attr), name)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)


def new_doc(lab):
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)
        footer_p = section.footer.paragraphs[0]
        footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = footer_p.add_run("第 ")
        set_font(r, BODY, 9, color=(0x88, 0x88, 0x88))
        add_page_number(footer_p)
        r2 = footer_p.add_run(" 页")
        set_font(r2, BODY, 9, color=(0x88, 0x88, 0x88))

    normal = doc.styles["Normal"]
    normal.font.name = BODY
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(3)

    for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
        st = doc.styles[name]
        st.font.name = HEAD
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor(0x1D, 0x3D, 0x5C)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), HEAD)
        st.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 8)
        st.paragraph_format.space_after = Pt(4)
    return doc


def add_cover(doc, lab_key, lab):
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run("《生物医学数据库实验指导书 - 2026》"), HEAD, 20, True, (0x16, 0x23, 0x3A))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    label = {"lab5": "实验五", "lab6": "实验六", "lab7": "实验七", "lab8": "实验八"}[lab_key]
    set_font(p.add_run(f"{label}  实验报告"), HEAD, 22, True, (0x25, 0x63, 0xEB))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    set_font(p.add_run(lab["title"]), HEAD, 15, False, (0x4B, 0x5A, 0x72))

    for _ in range(5):
        doc.add_paragraph()

    for line in ("姓    名：____________________", "学    号：____________________",
                 "班    级：____________________", "指导教师：____________________",
                 "日    期：2026 年 12 月"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(10)
        set_font(p.add_run(line), BODY, 13)

    doc.add_page_break()


def add_para(doc, text_value, indent=True, size=10.5):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)
    set_font(p.add_run(text_value), BODY, size)


def add_item(doc, text_value):
    """列表项：编号沿用原文（文本里已带“1.”），不依赖 Word 的自动编号，避免跨列表续号。"""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.85)
    p.paragraph_format.space_after = Pt(3)
    set_font(p.add_run(text_value), BODY, 10.5)
    return p


def add_bullet(doc, text_value):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    p.paragraph_format.space_after = Pt(3)
    set_font(p.add_run("· " + text_value), BODY, 10.5)
    return p


def add_callout(doc, text_value):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    set_font(p.add_run("◆ " + text_value), BODY, 10, True, (0x1D, 0x4E, 0xD8))


def add_code(doc, title, body):
    if title:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        set_font(p.add_run(title), HEAD, 9.5, False, (0x6B, 0x72, 0x80))
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.space_after = Pt(8)
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:fill"), "F3F5F9")
    p._p.get_or_add_pPr().append(shading)
    lines = body.split("\n")
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_font(run, MONO, 8.5, color=(0x1F, 0x29, 0x37))
        if i < len(lines) - 1:
            run.add_break()


def add_table(doc, title, rows, widths=None, size=9):
    if title:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        set_font(p.add_run(title), HEAD, 9.5, False, (0x6B, 0x72, 0x80))
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_i, row in enumerate(rows):
        cells = t.add_row().cells
        for c_i, value in enumerate(row):
            cells[c_i].text = ""
            para = cells[c_i].paragraphs[0]
            run = para.add_run(str(value))
            set_font(run, HEAD if r_i == 0 else BODY, size, r_i == 0)
            if r_i == 0:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def add_image(doc, name, caption, width=15.4):
    path = os.path.join(SHOTS, name)
    if not os.path.exists(path):
        print("  [missing]", name)
        return
    doc.add_picture(path, width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    set_font(cap.add_run(caption), BODY, 9, False, (0x6B, 0x72, 0x80))


def render_insert(doc, item):
    kind = item[0]
    if kind == "image":
        add_image(doc, item[1], item[2], item[3] if len(item) > 3 else 15.4)
    elif kind == "code":
        add_code(doc, item[1], item[2])
    elif kind == "table":
        add_table(doc, item[1], item[2], item[3] if len(item) > 3 else None)
    elif kind == "text":
        add_para(doc, item[1])
        if item[2]:
            cap = doc.add_paragraph()
            set_font(cap.add_run(item[2]), BODY, 9, False, (0x6B, 0x72, 0x80))


def flush_inserts(doc, items, used=None):
    """按顺序插入图片/代码/表格；used 用于避免同一张截图在正文里重复出现。"""
    for item in items or []:
        if used is not None and item[0] == "image":
            if item[1] in used:
                continue
            used.add(item[1])
        render_insert(doc, item)


def build(lab_key, lab, guide_blocks):
    doc = new_doc(lab)
    add_cover(doc, lab_key, lab)

    # 标题
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run(f"{guide_blocks['title'].replace('　', ' ')}"), HEAD, 16, True, (0x16, 0x23, 0x3A))
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p2.add_run("实 验 报 告"), HEAD, 12, False, (0x4B, 0x5A, 0x72))
    doc.add_paragraph()

    current_section = None
    used_section = set()
    in_result = False
    answer_index = 0
    result_index = 0
    pending_note = False

    for block in guide_blocks["blocks"]:
        kind, value = block["kind"], block["text"]

        if kind == "h1":
            continue  # 已经在封面与标题里呈现

        if kind == "h2":
            flush_inserts(doc, lab["section"].get(current_section) if current_section else None, used_section)
            current_section = None
            in_result = value.startswith("四")
            doc.add_heading(value, level=1)
            if in_result:
                result_index = 0
            if value.startswith("五"):
                pending_note = True
            continue

        if kind == "h3":
            flush_inserts(doc, lab["section"].get(current_section) if current_section else None, used_section)
            m = re.match(r"^(\d+\.\d+)", value)
            current_section = m.group(1) if m else None
            doc.add_heading(value, level=2)
            continue

        if kind == "p":
            # PDF 有时候把编号项识别成了普通段落，这里按“1. ”补回列表
            if re.match(r"^\d+\.\s", value):
                if in_result:
                    result_index += 1
                    add_item(doc, value)
                    flush_inserts(doc, lab["result"].get(result_index))
                elif pending_note:
                    num = re.match(r"^(\d+)", value)
                    idx = int(num.group(1)) - 1 if num else answer_index
                    add_item(doc, value)
                    if 0 <= idx < len(lab["answers"]):
                        p = doc.add_paragraph()
                        p.paragraph_format.left_indent = Cm(1.4)
                        p.paragraph_format.space_after = Pt(6)
                        set_font(p.add_run("参考回答：" + lab["answers"][idx]), BODY, 10, False, (0x33, 0x41, 0x55))
                    answer_index = idx + 1
                else:
                    add_item(doc, value)
            else:
                add_para(doc, value)
            continue

        if kind == "li":
            numbered = bool(re.match(r"^\d+\.\s", value))
            if in_result:
                result_index += 1
                add_item(doc, value) if numbered else add_bullet(doc, value)
                flush_inserts(doc, lab["result"].get(result_index))
                continue
            if pending_note:
                # 思考题：先列原始问题，再给参考回答
                num = re.match(r"^(\d+)", value)
                idx = int(num.group(1)) - 1 if num else answer_index
                add_item(doc, value) if numbered else add_bullet(doc, value)
                if 0 <= idx < len(lab["answers"]):
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Cm(1.4)
                    p.paragraph_format.space_after = Pt(6)
                    set_font(p.add_run("参考回答：" + lab["answers"][idx]), BODY, 10, False, (0x33, 0x41, 0x55))
                answer_index = idx + 1
                continue
            add_item(doc, value) if numbered else add_bullet(doc, value)
            continue

        if kind == "callout":
            add_callout(doc, value)
            continue

        if kind == "code":
            add_code(doc, None, value)
            continue

        if kind == "tree_placeholder":
            add_code(doc, "目录结构", TREE)
            continue

        if kind == "table_placeholder":
            rows = FAQ1 if value == "faq1" else FAQ2
            add_table(doc, None, rows, [4.2, 5.4, 6.0])
            continue

    flush_inserts(doc, lab["section"].get(current_section) if current_section else None, used_section)

    out = os.path.join(DOCS, lab["file"])
    doc.save(out)
    print("saved:", out, "paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))


def main():
    with open(GUIDE, encoding="utf-8") as fh:
        data = json.load(fh)
    for key, lab in LABS.items():
        build(key, lab, data[key])


if __name__ == "__main__":
    main()
