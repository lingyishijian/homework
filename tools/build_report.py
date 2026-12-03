"""生成实验报告 docx：生物医学数据库实验五~八。"""

import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SHOTS = os.path.join(DOCS, "screenshots")
OUT = os.path.join(DOCS, "生物医学数据库实验报告-实验五至八.docx")

BODY_FONT = "宋体"
HEAD_FONT = "黑体"
MONO_FONT = "Consolas"


def set_east_asia(run, font: str) -> None:
    run.font.name = font
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = rPr.makeelement(qn("w:rFonts"), {})
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font)
    rFonts.set(qn("w:ascii"), font)
    rFonts.set(qn("w:hAnsi"), font)


def build() -> Document:
    doc = Document()

    # 页面与默认样式
    for section in doc.sections:
        section.top_margin = Cm(2.3)
        section.bottom_margin = Cm(2.3)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.paragraph_format.line_spacing = 1.45
    normal.paragraph_format.space_after = Pt(3)

    for name, size in (("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11)):
        style = doc.styles[name]
        style.font.name = HEAD_FONT
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0x1D, 0x3D, 0x5C)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), HEAD_FONT)
        style.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 9)
        style.paragraph_format.space_after = Pt(5)

    return doc


DOCUMENT = build()


def h1(text: str) -> None:
    p = DOCUMENT.add_heading(text, level=1)
    for run in p.runs:
        set_east_asia(run, HEAD_FONT)


def h2(text: str) -> None:
    p = DOCUMENT.add_heading(text, level=2)
    for run in p.runs:
        set_east_asia(run, HEAD_FONT)


def h3(text: str) -> None:
    p = DOCUMENT.add_heading(text, level=3)
    for run in p.runs:
        set_east_asia(run, HEAD_FONT)


def p(text: str, bold: bool = False, indent: bool = True, size: float = 10.5) -> None:
    para = DOCUMENT.add_paragraph()
    if indent:
        para.paragraph_format.first_line_indent = Pt(21)
    run = para.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    set_east_asia(run, BODY_FONT)


def bullet(text: str) -> None:
    para = DOCUMENT.add_paragraph(style="List Bullet")
    run = para.add_run(text)
    run.font.size = Pt(10.5)
    set_east_asia(run, BODY_FONT)


def code(text: str) -> None:
    para = DOCUMENT.add_paragraph()
    para.paragraph_format.left_indent = Cm(0.6)
    para.paragraph_format.space_before = Pt(4)
    para.paragraph_format.space_after = Pt(6)
    run = para.add_run(text)
    run.font.name = MONO_FONT
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    shading = para._p.get_or_add_pPr().makeelement(qn("w:shd"), {})
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:fill"), "F2F4F7")
    para._p.get_or_add_pPr().append(shading)


def table(headers: list[str], rows: list[list[str]], widths=None, size: float = 9.5) -> None:
    t = DOCUMENT.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = ""
        para = hdr[i].paragraphs[0]
        run = para.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        set_east_asia(run, HEAD_FONT)
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            para = cells[i].paragraphs[0]
            run = para.add_run(str(text))
            run.font.size = Pt(size)
            set_east_asia(run, BODY_FONT)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    DOCUMENT.add_paragraph().paragraph_format.space_after = Pt(2)


def image(name: str, caption: str, width: float = 16.0) -> None:
    path = os.path.join(SHOTS, name)
    if not os.path.exists(path):
        return
    DOCUMENT.add_picture(path, width=Cm(width))
    DOCUMENT.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap = DOCUMENT.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(caption)
    run.font.size = Pt(9)
    run.italic = True
    run.font.color.rgb = RGBColor(0x55, 0x5F, 0x6D)
    set_east_asia(run, BODY_FONT)


# ------------------------------------------------------------------ 封面
title = DOCUMENT.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(90)
run = title.add_run("《生物医学数据库实验指导书 - 2026》")
run.bold = True
run.font.size = Pt(20)
set_east_asia(run, HEAD_FONT)

sub = DOCUMENT.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("实验五 ~ 实验八  实验报告")
run.bold = True
run.font.size = Pt(16)
set_east_asia(run, HEAD_FONT)

DOCUMENT.add_paragraph()
info = DOCUMENT.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = info.add_run(
    "实验项目：生物样本库管理系统（供体 / 样本 / 用户）\n"
    "技术栈：Flask + Flask-SQLAlchemy + Flask-Migrate + Flask-WTF + Flask-Login + PostgreSQL(Psycopg 3) + Waitress\n"
    "姓    名：______________　　学    号：______________\n"
    "班    级：______________　　日    期：2026 年 11 月 27 日"
)
run.font.size = Pt(11.5)
set_east_asia(run, BODY_FONT)

DOCUMENT.add_page_break()

# ------------------------------------------------------------------ 一、概述
h1("一、实验概述")
p("本报告记录实验五至实验八的完成情况。四个实验围绕同一套“生物样本库管理系统”展开：实验五搭骨架、建模型、"
  "做供体的增删改查；实验六在骨架上加数据概览、关联录入、五类查询、CSV 导出、图表与分页；实验七引入用户与"
  "角色权限；实验八把网站从开发模式切换为 Waitress 生产部署。")

h2("1.1 实验环境")
table(
    ["项目", "实际环境", "说明"],
    [
        ["操作系统", "Windows 11 专业版", "实验要求 Windows"],
        ["Python", "3.12.16", "由 uv 管理的项目虚拟环境 .venv"],
        ["PostgreSQL", "19.0（服务 postgresql-x64-19 运行中）", "实验库：class_flsak"],
        ["Flask", "3.1.3", ""],
        ["Flask-SQLAlchemy", "3.1.1", "SQLAlchemy 2.1.9"],
        ["Flask-Migrate", "4.1.0", "Alembic 1.20.1"],
        ["Flask-WTF / WTForms", "1.3.0 / 3.3.2", "CSRF + 表单校验"],
        ["Flask-Login", "0.6.3", "会话与登录状态"],
        ["psycopg", "3.3.9（psycopg[binary]）", "连接串前缀 postgresql+psycopg://"],
        ["Waitress", "3.0.2", "生产 WSGI 服务器"],
        ["数据库（随项目提交）", "SQLite：db/demo.sqlite3", "不装 PostgreSQL 也能直接运行，数据随项目一起提交"],
        ["浏览器", "Chrome（Playwright 驱动截图）", "截图见 docs/screenshots"],
    ],
    widths=[3.6, 7.0, 5.4],
)

h2("1.2 环境自检（检查点 1）")
p("三项基本能力均已验证通过：Python 可用、Flask 能启动、能连接 PostgreSQL 并执行查询。", indent=True)
code(
    "> .venv\\Scripts\\python.exe --version\n"
    "Python 3.12.16\n\n"
    "> .venv\\Scripts\\python.exe -c \"from myflaskapp import create_app; app=create_app(); print(app.config['SQLALCHEMY_DATABASE_URI'])\"\n"
    "postgresql+psycopg://postgres:****@127.0.0.1:5432/class_flsak\n\n"
    "> Invoke-WebRequest http://127.0.0.1:5000/ -UseBasicParsing\n"
    "status=200  length=4872      # 首页可访问\n\n"
    "> psql -U postgres -d class_flsak -c \"select count(*) from donor\"\n"
    " count\n-------\n    12      # 数据库连接成功、表可查询"
)
p("说明：实验库沿用环境中已创建好的 class_flsak；应用与原有 uv 项目（src 布局、.venv）整合，未另建虚拟环境。"
  "为便于提交与演示，项目在 db/ 下另附两份数据：db/demo.sqlite3（SQLite 演示库，默认数据库，开箱即用）与 "
  "db/class_flsak.sql（PostgreSQL 实验库备份，可用 db/restore_postgres.ps1 还原）。")

# ------------------------------------------------------------------ 二、结构
h1("二、项目结构说明（检查点 2）")
p("项目在原有 uv 工程（pyproject.toml + src 布局 + .venv）的框架上实现，应用包位于 src/myflaskapp，"
  "启动入口、迁移目录、测试与文档位于项目根目录。")
code(
    "E:\\flasks\\\n"
    "├── src\\myflaskapp\\\n"
    "│   ├── __init__.py      # create_app() 应用工厂 + 错误页 + CLI 注册\n"
    "│   ├── config.py        # Config / DevelopmentConfig / ProductionConfig\n"
    "│   ├── extensions.py    # db / migrate / csrf / login_manager（只创建不绑定）\n"
    "│   ├── models.py        # Donor / Sample / User\n"
    "│   ├── forms.py         # DonorForm / SampleForm / LoginForm / RoleForm / ResetPasswordForm\n"
    "│   ├── utils.py         # role_required(*roles) 角色校验装饰器\n"
    "│   ├── cli.py           # init-admin / seed-demo / init-db\n"
    "│   ├── main\\            # 首页蓝图（数据概览）\n"
    "│   ├── donor\\           # 供体蓝图（列表/详情/增/改/删）\n"
    "│   ├── sample\\          # 样本蓝图（关联录入/删除）\n"
    "│   ├── queries\\         # 查询蓝图（五个查询 + 图表 + CSV 导出）\n"
    "│   ├── auth\\            # 认证蓝图（登录/登出/用户管理）\n"
    "│   ├── templates\\       # 母版 base.html + 各页面 + errors\\401/403/404/500\n"
    "│   └── static\\css\\style.css\n"
    "├── migrations\\          # Flask-Migrate 迁移脚本（versions\\adcd7823bb13_initial_schema.py）\n"
    "├── tests\\smoke_test.py  # 端到端冒烟测试\n"
    "├── tools\\capture_screenshots.py  # 截图脚本\n"
    "├── docs\\screenshots\\    # 21 张运行截图\n"
    "├── run.py               # 启动入口（app = create_app()）\n"
    "├── start.bat            # Windows 生产模式启动脚本\n"
    "├── .env / .env.example  # 环境变量（.env 不入库）\n"
    "└── README.md            # 部署说明文档\n"
)
p("设计说明：扩展对象集中在 extensions.py 中“只创建、不绑定”，应用工厂负责 init_app 与蓝图注册，"
  "使得 models、蓝图、CLI 都能直接 import 扩展对象而不会反向 import 工厂，避免了循环导入；"
  "同一份代码也能按不同配置类创建多个应用实例（开发 / 生产 / 测试）。")

# ------------------------------------------------------------------ 三、数据库
h1("三、数据库设计与表结构（检查点 5）")
p("共三张表：donor（供体，主实体）、sample（样本，与供体一对多）、app_user（系统用户）。"
  "约束设计上，donor.code 非空且唯一（用于演示唯一约束冲突），donor.name 与 disease_type 非空，"
  "sample.donor_id 外键指向 donor.id 并设置级联删除。")
table(
    ["表", "字段", "类型", "约束"],
    [
        ["donor", "id", "integer", "主键，自增"],
        ["donor", "code", "varchar(20)", "NOT NULL、UNIQUE（donor_code_key）"],
        ["donor", "name", "varchar(50)", "NOT NULL"],
        ["donor", "gender", "varchar(4)", "NOT NULL，默认“未知”"],
        ["donor", "age", "integer", "可空（0~120 由表单校验）"],
        ["donor", "disease_type", "varchar(50)", "NOT NULL，普通索引 ix_donor_disease_type"],
        ["donor", "created_at", "timestamp", "默认当前时间"],
        ["sample", "id", "integer", "主键"],
        ["sample", "donor_id", "integer", "NOT NULL，外键 → donor.id ON DELETE CASCADE，索引"],
        ["sample", "sample_type", "varchar(30)", "NOT NULL"],
        ["sample", "volume_ml", "numeric(8,2)", "可空"],
        ["sample", "collected_on", "date", "默认当天"],
        ["sample", "storage_location", "varchar(50)", "可空"],
        ["app_user", "id", "integer", "主键"],
        ["app_user", "username", "varchar(50)", "NOT NULL、UNIQUE"],
        ["app_user", "password_hash", "varchar(255)", "NOT NULL（只存哈希）"],
        ["app_user", "role", "varchar(20)", "NOT NULL，默认 viewer"],
        ["app_user", "created_at", "timestamp", "默认当前时间"],
    ],
    widths=[2.4, 3.4, 4.2, 6.0],
)
p("迁移流程（三条命令，检查点 5）：")
code(
    ".venv\\Scripts\\python.exe -m flask --app run:create_app db init\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app db migrate -m \"初始表结构：donor / sample / app_user\"\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app db upgrade\n\n"
    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'app_user'\n"
    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'donor'\n"
    "INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_donor_disease_type'\n"
    "INFO  [alembic.autogenerate.compare.tables] Detected added table 'sample'\n"
    "INFO  [alembic.runtime.migration] Running upgrade  -> adcd7823bb13, 初始表结构"
)
p("在 pgAdmin/psql 中核对：表名、字段类型、NOT NULL、UNIQUE 约束与索引均与设计一致；"
  "alembic_version 表中记录版本号 adcd7823bb13，说明迁移已被正确应用。")

# ------------------------------------------------------------------ 四、实验五
h1("四、实验五：骨架、建模与基础数据管理")
h2("4.1 配置与扩展对象（检查点 3）")
p("config.py 中以配置类组织参数，数据库连接串显式使用 postgresql+psycopg:// 前缀；"
  "SECRET_KEY 与 DATABASE_URL 支持从环境变量/.env 注入（python-dotenv），未配置时回退到开发默认值。")
code(
    "# src/myflaskapp/config.py 片段\n"
    "class Config:\n"
    "    SECRET_KEY = os.environ.get(\"SECRET_KEY\", \"dev-key\")\n"
    "    SQLALCHEMY_DATABASE_URI = os.environ.get(\"DATABASE_URL\", \"postgresql+psycopg://...\")\n"
    "    SQLALCHEMY_TRACK_MODIFICATIONS = False\n\n"
    "# src/myflaskapp/extensions.py\n"
    "db = SQLAlchemy();  migrate = Migrate();  csrf = CSRFProtect()\n"
    "login_manager = LoginManager()\n"
    "login_manager.login_view = \"auth.login\"\n"
    "login_manager.login_message = \"请先登录\""
)

h2("4.2 应用工厂与启动入口（检查点 4）")
code(
    "def create_app(config_name=None):\n"
    "    app = Flask(__name__)\n"
    "    app.config.from_object(get_config(config_name))\n"
    "    db.init_app(app); migrate.init_app(app, db)\n"
    "    csrf.init_app(app); login_manager.init_app(app)\n"
    "    from . import models          # 保证迁移能发现模型\n"
    "    # ... 注册 main / auth / donor / sample / queries 五个蓝图\n"
    "    register_error_handlers(app); register_commands(app)\n"
    "    return app"
)

h2("4.3 母版与首页（检查点 6）")
p("母版 base.html 提供导航栏、flash 消息区、内容占位块与静态资源引用；首页继承母版展示欢迎信息、"
  "数据概览与入口。导航栏按登录状态与角色渲染（未登录只显示“登录”）。")
image("02-dashboard.png", "图 4-1  首页（数据概览）：供体 12、样本 27、用户 3，数字与 pgAdmin 中 COUNT(*) 一致")

h2("4.4 供体列表：筛选与分页（检查点 7）")
p("列表路由使用 select(Donor) 构造查询，支持按疾病类型筛选与姓名/编号模糊搜索，"
  "用 db.paginate() 分页（每页 10 条）。页码做兜底：非数字、负数回退到第 1 页，"
  "超出总页数则重定向到最后一页；翻页链接携带当前筛选参数，条件不丢失。")
image("03-donor-list.png", "图 4-2  供体列表：表格展示 + 筛选条件 + 分页控件（第 1 / 2 页）")
image("04-donor-list-page2.png", "图 4-3  翻到第 2 页，筛选条件仍保留在 URL 与表单中")

h2("4.5 新增、编辑、删除（检查点 8~10）")
p("新增与编辑复用同一表单模板（donor/form.html），字段为：供体编号、姓名、性别、年龄、疾病类型，"
  "其中编号 / 姓名 / 疾病类型为必填，年龄限定 0~120。删除使用 POST 提交，模板中写成表单并携带 CSRF 令牌，"
  "同时带确认对话框；删除供体时按模型配置级联删除其样本。")
image("05-donor-add.png", "图 4-4  新增供体表单（复用 form.html，mode=add）")
image("08-donor-detail.png", "图 4-5  供体详情页：基本信息 + 关联样本列表 + 角色相关操作按钮")

h2("4.6 表单校验与约束冲突（检查点 11）")
p("两类错误都得到友好提示，未出现框架默认错误页：")
p("① 必填字段留空：字段下方显示字段级错误（“姓名不能为空”“疾病类型不能为空”），页面停留在表单页，"
  "输入内容不丢失；② 提交重复的供体编号：服务端捕获 IntegrityError，回滚会话后在编号字段下提示"
  "“该供体编号已存在，请更换后重试”，并给出顶部 flash 提示“保存失败：供体编号重复”。", indent=True)
image("06-form-validation.png", "图 4-6  表单校验失败：字段级错误信息（取自 WTForms validators）")
image("07-integrity-error.png", "图 4-7  唯一约束冲突：IntegrityError 被捕获后回滚并给出友好提示")

# ------------------------------------------------------------------ 五、实验六
h1("五、实验六：业务功能页、查询统计与数据展示")
h2("5.1 数据概览（检查点 1）")
p("首页用聚合查询统计各实体记录数：select(func.count()).select_from(Donor)，"
  "并额外展示疾病类型分布前 5（group_by + count + order_by desc）。页面数字与 "
  "pgAdmin 中 SELECT COUNT(*) 的结果一致（供体 12、样本 27、用户 3）。")

h2("5.2 关联数据录入（检查点 2）")
p("“添加样本”页面的“所属供体”下拉框选项由 ORM 查询动态生成（select(Donor).order_by(Donor.code)），"
  "提交后写入 sample 表并跳转到该供体详情页，详情页通过关系属性 donor.samples 展示其全部样本。")
image("09-sample-form.png", "图 5-1  关联录入页：下拉框选项从供体表动态加载")

h2("5.3 五个查询页面（检查点 3）")
p("五个页面均使用 SQLAlchemy 2.0 ORM 构造，查询条件通过 request.args 获取并在模板中回填，"
  "结果为空时显示“暂无符合条件的数据”；代码中不存在 text() 或字符串拼接 SQL。")
table(
    ["页面", "查询类型", "关键 ORM 构造", "结果示例"],
    [
        ["/queries/q1", "单表条件查询", "select(Donor).where(Donor.disease_type == 值)", "2型糖尿病 + 男 → 2 条"],
        ["/queries/q2", "多表连接查询", "select(...).join(Donor, Sample.donor_id == Donor.id) / isouter=True", "内/外连接可切换"],
        ["/queries/q3", "分组统计", "select(disease_type, func.count(Sample.id)).group_by(...).order_by(count desc)", "6 个分组"],
        ["/queries/q4", "带 HAVING 的分组查询", ".group_by(...).having(func.count(Sample.id) >= 阈值)", "阈值 3 → 5 组"],
        ["/queries/q5", "嵌套查询", "Donor.id.in_(select(Donor.id).where(同病种))", "D001 → 同病种其他供体"],
    ],
    widths=[2.6, 3.2, 7.0, 3.6],
)
image("10-query1.png", "图 5-2  查询一：按疾病类型与性别筛选（条件回填到下拉框）")
image("11-query2-outer.png", "图 5-3  查询二：外连接，保留没有样本的供体（样本字段显示“—”）")
image("12-query3-group.png", "图 5-4  查询三：按疾病类型分组统计样本数与供体数，按样本数降序")
image("13-query4-having.png", "图 5-5  查询四：HAVING 过滤，只保留样本数 ≥ 3 的疾病类型")
image("14-query5-subquery.png", "图 5-6  查询五：以 D001 为参照，用子查询 + IN 找同疾病类型的其他供体")
image("16-empty-state.png", "图 5-7  空结果状态：显示“暂无符合条件的数据”而非空白表格")

h2("5.4 CSV 导出（检查点 4）")
p("查询一、二、三均提供“导出 CSV”按钮，链接携带当前查询参数；后端用与查询页相同的 ORM 语句取数，"
  "写入 CSV 后返回下载响应。中文文件名遵循 RFC 8187，使用 filename*=UTF-8''+百分号编码，"
  "同时保留 ASCII 兜底文件名；内容前加 UTF-8 BOM，Excel 打开中文不乱码。实测响应头：")
code(
    "Content-Type: text/csv; charset=utf-8\n"
    "Content-Disposition: attachment; filename=export.csv;\n"
    "                     filename*=UTF-8''%E4%BE%9B%E4%BD%93%E6%9F%A5%E8%AF%A2%E7%BB%93%E6%9E%9C.csv\n"
    "（百分号编码解码后为“供体查询结果.csv”，Chrome / Edge 下载时显示中文文件名）"
)

h2("5.5 图表展示（检查点 5）")
p("图表页后端执行分组统计，把结果整理为 labels / values 两组数据，通过模板的 tojson 过滤器安全注入 JavaScript，"
  "前端引入 Chart.js（CDN）在 canvas 上初始化柱状图；数据为空时渲染“暂无数据，无法生成图表”提示而不是空白画布。")
image("15-chart.png", "图 5-8  Chart.js 柱状图：各疾病类型样本数，数据与查询三结果一致")

h2("5.6 列表分页（检查点 6）")
p("供体列表使用 db.paginate() 实现分页，每页 10 条，通过 URL 参数 page 指定；"
  "非法页码（负数、非数字、超出总页数）均做了兜底；分页导航提供上一页/下一页/页码/当前页与总页数；"
  "翻页链接由 url_for 生成并带上 disease_type、q 参数，因此筛选条件不会丢失（见图 4-2、4-3）。")

# ------------------------------------------------------------------ 六、实验七
h1("六、实验七：用户认证、角色权限与会话管理")
h2("6.1 用户模型与密码存储（检查点 1）")
p("User 模型（表 app_user）包含用户名、密码哈希、角色、创建时间；用户名唯一且非空；"
  "set_password() 用 werkzeug.security.generate_password_hash 生成哈希（默认 scrypt + 随机盐），"
  "check_password() 校验。数据库中看不到明文密码；迁移后 app_user 表结构与设计一致。")
table(
    ["角色", "代码", "查看", "新增/编辑", "删除", "用户管理"],
    [
        ["管理员", "admin", "✓", "✓", "✓", "✓"],
        ["录入员", "technician", "✓", "✓", "✗", "✗"],
        ["访客", "viewer", "✓", "✗", "✗", "✗"],
    ],
    widths=[3.0, 3.0, 2.4, 3.0, 2.4, 3.0],
)

h2("6.2 登录状态管理（检查点 2）")
p("集成 Flask-Login：扩展文件中创建 login_manager 并设置 login_view = auth.login、login_message = 请先登录；"
  "工厂中注册 user_loader，按会话中的 user_id 取用户。登录成功建立会话并跳回 next 参数指向的站内地址"
  "（已做开放重定向防护）；登出清除会话。登录失败统一提示“用户名或密码错误”，不区分账号不存在与密码错误。")
image("01-login.png", "图 6-1  登录页：未登录访问 /donor/ 被重定向到登录页，并带 next 参数")

h2("6.3 路由级权限控制（检查点 3）")
code(
    "def role_required(*roles):\n"
    "    def decorator(view):\n"
    "        @wraps(view)\n"
    "        def wrapper(*args, **kwargs):\n"
    "            if not current_user.is_authenticated:\n"
    "                return login_manager.unauthorized()   # 未登录 → 跳登录页\n"
    "            if current_user.role not in roles:\n"
    "                abort(403)                            # 已登录但无权限 → 403\n"
    "            return view(*args, **kwargs)\n"
    "        return wrapper\n"
    "    return decorator"
)
p("新增/编辑路由使用 @role_required(\"admin\", \"technician\")，删除路由使用 @role_required(\"admin\")；"
  "删除路由只允许 POST，用 GET 访问返回 405。实测：访客访问 /donor/add 与 POST /sample/add 均返回 403；"
  "未登录访问受保护页面返回 302 跳转登录页而不是 403。")

h2("6.4 模板级权限控制（检查点 4）")
p("导航栏、列表页操作按钮、详情页按钮都按 current_user.can_edit / can_delete 条件渲染："
  "访客看不到“新增供体”“编辑”“删除”，录入员看不到“删除”和“用户管理”。前端隐藏与后端拦截同时生效。")
image("21-technician-list.png", "图 6-2  录入员视角：有“新增供体”和“编辑”，没有“删除”")
image("19-viewer-list.png", "图 6-3  访客视角：只有“详情”，没有任何写操作入口")

h2("6.5 用户管理（检查点 5）")
p("管理员可进入用户管理页，查看用户列表、调整他人角色、重置他人密码；为避免把最后一个管理员降级，"
  "禁止修改当前登录账号自己的角色。录入员与访客访问 /users 均返回 403。调整角色或重置密码后，"
  "已登录用户的会话不立即失效，但其权限在下一个请求即按新角色生效（角色实时从数据库读取）；"
  "如需强制下线，可结合 Flask-Login 的 session_protection 或维护 session 版本号。")
image("17-users.png", "图 6-4  用户管理页（仅管理员可见）：角色下拉框 + 重置密码")

h2("6.6 初始账号与错误页（检查点 6）")
p("通过自定义 CLI 命令 flask init-admin 创建三个默认账号（admin/admin123、technician/tech123、viewer/viewer123），"
  "全新环境按 README 执行迁移与初始化即可登录；README 中已提示首次登录后修改密码。"
  "注册了 401、403、404、500 四个错误页，风格与站点一致并提供返回首页/登录页的链接。")
image("20-403.png", "图 6-5  403 无权访问页（访客直接访问新增路由）")
image("18-404.png", "图 6-6  404 页面不存在（自定义错误页，未出现框架默认页）")

# ------------------------------------------------------------------ 七、实验八
h1("七、实验八：网站部署与生产环境配置")
h2("7.1 部署前检查（检查点 1）")
table(
    ["检查项", "结果"],
    [
        ["项目在开发模式下功能完整（实验五~七正常）", "通过：冒烟测试 40 项断言全部 PASS"],
        ["数据库迁移已执行到最新，flask db upgrade 无报错", "通过：当前版本 adcd7823bb13，upgrade 无输出即已最新"],
        ["依赖已记录且包含 Waitress", "通过：pyproject.toml / requirements.txt 均包含 waitress"],
        ["启动代码仅在 if __name__ == \"__main__\" 下执行", "通过：run.py 中 app.run() 位于主程序入口内"],
    ],
    widths=[9.0, 9.4],
)

h2("7.2 安装 Waitress 并测试启动（检查点 2）")
code(
    "> .venv\\Scripts\\waitress-serve.exe --host 127.0.0.1 --port 8080 --call run:create_app\n"
    "Serving on http://127.0.0.1:8080\n\n"
    "> curl.exe -s -o NUL -w \"home=%{http_code}\\n\" http://127.0.0.1:8080/\n"
    "home=200\n"
    "> curl.exe -s -o NUL -w \"donor=%{http_code}\\n\" http://127.0.0.1:8080/donor/\n"
    "donor=302（未登录跳转登录页，符合预期）\n"
    "> curl.exe -s -o NUL -w \"404=%{http_code}\\n\" http://127.0.0.1:8080/no-such-page\n"
    "404=404"
)
p("说明：--call 用于应用工厂；关闭终端后服务停止。8080 端口下功能与开发模式一致。")

h2("7.3 生产环境配置（检查点 3）")
table(
    ["配置项", "开发配置", "生产配置"],
    [
        ["DEBUG", "True", "False（ProductionConfig）"],
        ["SECRET_KEY", ".env 中的开发密钥", "环境变量注入，不写入代码"],
        ["DATABASE_URL", ".env", "环境变量注入"],
        ["SESSION_COOKIE_HTTPONLY", "默认", "True"],
        ["SESSION_COOKIE_SAMESITE", "默认", "Lax"],
        ["SESSION_COOKIE_SECURE", "—", "注释保留，上 HTTPS 后开启"],
        ["Flask-DebugToolbar 等调试扩展", "未安装", "未安装 / 未启用"],
    ],
    widths=[5.4, 5.6, 7.4],
)
p("验证：生产模式访问不存在的路由返回 404 自定义页，页面中不含 Traceback 或 Werkzeug Debugger 字样"
  "（curl 抓取页面检查 has_custom_page=True、has_debug=False），说明调试信息已关闭。")

h2("7.4 启动脚本（检查点 4）")
code(
    "@echo off\n"
    "cd /d \"%~dp0\"\n"
    "if exist \".venv\\Scripts\\activate.bat\" call \".venv\\Scripts\\activate.bat\"\n"
    "if not defined SECRET_KEY set SECRET_KEY=change-me-in-production\n"
    "set FLASK_CONFIG=production\n"
    "waitress-serve --host 127.0.0.1 --port 8080 --call run:create_app"
)
p("为避免密码入库，脚本本身不写数据库密码：DATABASE_URL 由根目录 .env（已加入 .gitignore）经 python-dotenv 读取，"
  "也可改为系统环境变量；这一点在实验报告的“问题与改进”中说明。")

h2("7.5 注册为后台服务（检查点 5，可选）")
p("按指导书用 NSSM 注册服务的步骤已写入 README（Path 指向 .venv\\Scripts\\waitress-serve.exe，"
  "Startup directory 为项目根目录，Arguments 为 --host 127.0.0.1 --port 8080 --call run:create_app，"
  "Environment 中配置 FLASK_CONFIG 与 SECRET_KEY）。本次实验以命令行方式验证了生产启动与功能一致性，"
  "未在本机实际安装系统服务，属可选项未做，其余检查点均已完成。")

h2("7.6 部署验证清单（检查点 6）")
table(
    ["#", "验证项", "结果"],
    [
        ["1", "首页可访问，数据概览数字正确", "通过（8080 端口 200，12 / 27 / 3）"],
        ["2", "管理员账号可登录，功能与开发模式一致", "通过"],
        ["3", "访客账号登录后权限限制生效", "通过（新增/删除/用户管理均 403）"],
        ["4", "查询页面正常返回结果并可导出 CSV", "通过（查询一导出中文文件名正常）"],
        ["5", "图表页面正常渲染", "通过（Chart.js 柱状图）"],
        ["6", "备份功能（若已实现）", "本实验未实现数据库备份模块，不适用"],
        ["7", "关闭调试后访问不存在路由不显示调试信息", "通过（自定义 404 页，无堆栈）"],
    ],
    widths=[1.2, 9.0, 8.2],
)

# ------------------------------------------------------------------ 八、排错
h1("八、实验过程中的问题与解决方式")
h2("8.1 约束冲突：重复供体编号导致 500")
p("现象：在新增页提交已存在的编号 D001，最初出现框架默认错误页（500），无法定位原因。")
p("报错原文（服务端异常）：")
code(
    "sqlalchemy.exc.IntegrityError: (psycopg.errors.UniqueViolation)\n"
    "重复键值违反唯一约束 \"donor_code_key\"\n"
    "DETAIL:  键 (code)=(D001) 已存在。"
)
p("原因：数据库唯一约束在 commit 时抛出 IntegrityError，而路由没有捕获，异常冒泡成 500。")
p("修复：在 add_donor / edit_donor 中对 db.session.commit() 做 try/except IntegrityError，"
  "先 db.session.rollback() 回滚失败事务（否则会话处于不可用状态，后续查询会报 PendingRollbackError），"
  "再把错误挂到 form.code.errors 并 flash 提示，返回表单页；页面不再出现框架默认错误页（图 4-7）。")

h2("8.2 表单校验：必填字段留空没有提示")
p("现象：表单模板最初只渲染了输入框，提交空表单后页面刷新但看不到任何错误信息，用户不知道哪里填错。")
p("原因：WTForms 把错误存放在 form.<field>.errors 中，模板没有渲染该列表；浏览器端也未加 required 属性。")
p("修复：模板中为每个字段加 {% for error in form.<field>.errors %} 输出，并给 has-error 类做红框高亮；"
  "表单加 novalidate 让校验完全由服务端负责，保证“服务端校验”这一要求（图 4-6）。")

h2("8.3 迁移脚本中没有新表")
p("现象：执行 flask db migrate 后生成的脚本只有空 upgrade()，数据库里没有建表。")
p("原因：模型文件没有被导入，Alembic 的 metadata 中没有任何表。修复：在应用工厂 create_app() 中显式 "
  "from . import models，重新生成迁移后正常检测到 donor / sample / app_user 三张表。")

h2("8.4 连接串缺少 +psycopg 导致驱动错误")
p("现象：最初连接串写成 postgresql://...，运行时报 ModuleNotFoundError: No module named 'psycopg2'。")
p("原因：SQLAlchemy 2.x 对 postgresql:// 默认回退到 psycopg2 方言。修复：连接串改为 "
  "postgresql+psycopg://...，并在 pyproject 中使用 psycopg[binary]。")

h2("8.5 截图与显示相关的小问题")
p("截图脚本最初用 button[type=submit] 定位登录按钮超时：WTForms 的 SubmitField 实际渲染为 "
  "<input type=\"submit\" id=\"submit\">，改为按 id 定位后正常；服务器返回的 404 静态资源是浏览器自动请求 "
  "favicon.ico，已在母版中加入内联 SVG 图标消除该请求。")

# ------------------------------------------------------------------ 九、思考题
h1("九、思考题")

h2("实验五")
p("1. 扩展对象为何单独存放于一个文件，而不是在应用工厂中直接创建？", bold=True, indent=False)
p("因为模型、蓝图、CLI 都需要使用数据库等扩展对象，如果它们反过来从工厂模块导入，就会与工厂导入模型形成循环导入。"
  "把扩展对象放在 extensions.py 中“只创建、不绑定”，各方都只依赖这个无依赖的模块，工厂再调用 init_app 完成绑定；"
  "同时扩展对象不与某个 Flask 实例绑定，同一进程可以创建多个应用（开发/生产/测试）而互不干扰。")
p("2. 模型修改后为何必须重新迁移，仅重启服务为何不够？", bold=True, indent=False)
p("模型只是 Python 层的表结构描述，数据库里的真实结构由 DDL 决定。重启服务只会重新导入模型，不会执行任何 DDL，"
  "新增列在数据库里并不存在，查询会直接报 column does not exist；而且绕过迁移手工改库会让各环境结构不一致、"
  "无法回滚。迁移脚本把结构变更固化、可版本化、可在任何环境重放，所以改模型后必须 migrate + upgrade。")
p("3. 删除操作为何使用 POST 而非 GET？模板中的删除按钮是如何实现的？", bold=True, indent=False)
p("GET 应当安全且幂等，浏览器预取、爬虫、刷新、历史回退都可能重复触发；用 GET 做删除会出现“刷新一下就删一条”"
  "甚至被第三方链接诱导删除。POST 有明确副作用语义，还能配合 CSRF 令牌防止跨站伪造。模板中写成 "
  "<form method=\"post\" action=...> 内含 csrf_token 隐藏域和一个提交按钮，并用 onsubmit 的 confirm 做二次确认，"
  "路由只接受 POST（GET 访问返回 405）。")
p("4. 捕获完整性约束异常后，为何必须先回滚会话？", bold=True, indent=False)
p("commit 失败后 SQLAlchemy 的 Session 处于“需要回滚”的失效状态，事务在数据库端也已中止；"
  "此时继续查询会抛 PendingRollbackError，即使不报错也可能读到脏数据。先 rollback() 会结束失败事务、"
  "释放连接并把会话恢复到可用状态，之后才能安全地重新渲染页面或继续其他查询。")
p("5. 连接串中 +psycopg 的作用是什么？省略会怎样？", bold=True, indent=False)
p("+psycopg 用于指定 SQLAlchemy 使用 Psycopg 3 方言。省略时 SQLAlchemy 2.x 会把 postgresql:// 当作 psycopg2 方言，"
  "于是需要安装 psycopg2/psycopg2-binary，否则报 No module named 'psycopg2'。两者安装与配置不同："
  "Psycopg 3 包名为 psycopg（实验要求 psycopg[binary]），连接串为 postgresql+psycopg://；"
  "psycopg2 包名为 psycopg2 或 psycopg2-binary，连接串为 postgresql:// 或 postgresql+psycopg2://。")

h2("实验六")
p("1. 多表连接查询中，内连接与外连接的选择依据是什么？", bold=True, indent=False)
p("依据是是否需要保留“没有匹配子记录”的父记录。本实验查询二默认用内连接，只列出有样本的供体，用于统计和展示"
  "样本明细；当需要检查“哪些供体还没有样本”时切换到外连接（isouter=True），此时无样本的供体仍会出现，"
  "样本字段为 NULL，页面显示为“—”。")
p("2. where() 与 having() 在分组统计中的语义与执行顺序有何区别？", bold=True, indent=False)
p("where 在分组之前对行过滤，不能引用聚合函数；having 在 group by 之后对分组结果过滤，可以引用 count/sum 等聚合。"
  "执行顺序是 FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY。本实验查询四“样本数 ≥ 阈值”只能用 having，"
  "查询一“疾病类型 = 某值”用的是 where。")
p("3. 分页查询在数据量很大时，偏移量分页有什么性能局限？可考虑什么替代方案？", bold=True, indent=False)
p("OFFSET 分页要扫描并丢弃前 N 行，深分页时成本随偏移量线性增长，翻到后面越来越慢，且并发插入会导致记录重复或漏读。"
  "替代方案：keyset/seek 分页（记住上一页最后一条的 id 或排序键，用 WHERE id > :last LIMIT n）、游标分页、"
  "以及把总数缓存起来避免每次都 count(*)。")
p("4. CSV 导出数据量达到十万行时当前实现可能有什么问题？如何改进？", bold=True, indent=False)
p("当前实现把全部结果一次性查进内存、拼成字符串再整体返回，十万行会占用大量内存，响应时间变长并可能超时；"
  "同时长事务会占用数据库连接。改进：用 yield 流式生成（Response(stream_with_context(...))）、"
  "服务端分批查询（yield_per / 按主键区间循环）、或改为后台任务生成文件后提供下载链接。")
p("5. 与原生 SQL 相比，ORM 在安全性、可读性、可移植性上各有什么优势？", bold=True, indent=False)
p("安全性：ORM 全程参数化绑定，天然避免 SQL 注入，不需要手工转义；可读性：join/group_by/having 是声明式构造，"
  "结构清晰、IDE 可补全、可复用于不同页面与导出；可移植性：同一语句由方言层翻译成目标数据库 SQL，"
  "换数据库时基本不用改代码。结合本实验，查询四的 having 与查询五的 in_(subquery) 用 ORM 表达都很直观。")

h2("实验七")
p("1. 认证与授权分别解决什么问题？本实验中各由哪部分实现？", bold=True, indent=False)
p("认证解决“你是谁”，确认身份并维持登录状态；授权解决“你能做什么”，在已认证的前提下判断权限。"
  "本实验的认证由 auth 蓝图（登录/登出路由）、werkzeug 密码哈希校验和 Flask-Login 的会话机制实现；"
  "授权由 utils.role_required 装饰器（路由级）和模板中的 current_user.can_edit/can_delete 条件渲染（视图级）共同实现。")
p("2. 密码哈希为何要加盐？werkzeug.security 默认使用哪种算法？与直接用 MD5 有何区别？", bold=True, indent=False)
p("加盐让相同密码得到不同哈希，抵御彩虹表与“撞库”式的批量比对。werkzeug.security 默认使用 scrypt（带随机盐、"
  "计算代价可调）。MD5 是快速、无盐、不可调参数的摘要，攻击者可用 GPU 每秒尝试数十亿次，"
  "且相同密码哈希相同；scrypt 故意消耗内存与时间，使暴力破解成本极高。")
p("3. 只在模板中隐藏按钮而不在路由中校验，会带来什么风险？", bold=True, indent=False)
p("前端隐藏只是界面层的“看不见”，路由仍然存在。攻击者可以登录访客账号后直接用 curl/Postman 构造 "
  "POST /donor/5/delete 并带上自己的会话 Cookie 与 CSRF 令牌，就能越权删除数据；"
  "或者直接用浏览器地址栏访问 /donor/add 绕过按钮。本实验因此要求“模板隐藏 + 路由拦截”双层生效。")
p("4. 登录校验与角色校验装饰器的顺序写反可能导致什么现象？为什么？", bold=True, indent=False)
p("若先做角色校验再做登录校验，未登录用户的 current_user 是 AnonymousUserMixin，没有 role 属性，"
  "访问 current_user.role 会抛 AttributeError 变成 500，而不是跳转登录页；即使不报错，也会把“未登录”误判为“无权限”"
  "返回 403，用户找不到登录入口。所以未登录时应优先走 Flask-Login 的未授权流程（跳转登录页），"
  "已登录再判断角色。")
p("5. 若要实现“录入员只能修改自己创建的记录”，模型与校验逻辑应如何扩展？", bold=True, indent=False)
p("首先在 Donor（或其他业务表）上增加 created_by_id 外键（或记录创建人用户名），新增时写入 current_user.id；"
  "然后在编辑/删除路由中增加判断：if not current_user.is_admin and record.created_by_id != current_user.id: abort(403)；"
  "列表与详情模板据此隐藏他人的编辑按钮；进一步可把这段判断抽成 owns_or_admin 装饰器或 before_request 统一处理，"
  "并在查询列表时按角色追加过滤条件。")

h2("实验八")
p("1. 为什么 Flask 自带的开发服务器不适合生产环境？Waitress 在哪些方面更适合？", bold=True, indent=False)
p("开发服务器是为调试设计的：默认单进程、无并发治理，性能差且无超时/连接数限制；调试模式会暴露 Werkzeug 调试器，"
  "可执行任意代码；也没有优雅重启、多线程/多进程管理等能力。Waitress 是纯 Python 的多线程 WSGI 服务器，"
  "在 Windows 上无需编译依赖，能稳定处理并发请求、有请求超时与缓冲区限制、不带调试器，更适合长期运行。")
p("2. --host 127.0.0.1 与 --host 0.0.0.0 有什么区别？生产环境通常选哪种？", bold=True, indent=False)
p("127.0.0.1 只监听回环网卡，只有本机能访问；0.0.0.0 监听所有网卡，局域网内其他机器也能访问，同时也把服务暴露给了"
  "整个网络。生产环境通常让 Waitress 监听 127.0.0.1（或内网地址），前面加 Nginx/IIS 反向代理，"
  "由代理负责 TLS、限流、静态文件与访问控制，不直接让 Waitress 对外。")
p("3. 环境变量注入相比把配置写入代码有什么安全优势？启动脚本中仍有密码，这一矛盾如何进一步解决？", bold=True, indent=False)
p("配置与代码分离后，仓库里不含任何密钥，不同环境注入不同值，配合权限控制可限制谁能看到；"
  "代码泄露也不等于密钥泄露。启动脚本留密码的矛盾可以这样解决：把密码放进 Windows 凭据管理器/DPAPI、"
  "使用 NSSM 的 Environment 配置、使用 .pgpass 密码文件并限制其 ACL、或改用仅有最小权限的数据库账号并在"
  "部署时一次性注入环境变量。")
p("4. 注册为系统服务与手动双击启动脚本相比，对可用性有什么影响？", bold=True, indent=False)
p("服务随系统启动、无需用户登录，崩溃后可配置自动重启，可远程启停与查看状态，适合长期运行；"
  "双击脚本会随命令行窗口关闭而停止，机器重启或用户注销后不再运行，依赖人工操作，可用性明显更低。")
p("5. 如果网站需要被局域网内其他机器访问，当前部署方式需要做哪些调整？是否建议直接暴露 Waitress？", bold=True, indent=False)
p("需要把监听地址改为 0.0.0.0 或内网 IP，开放 Windows 防火墙对应端口，并配置好 SECRET_KEY、HTTPS 与 Cookie 安全属性，"
  "同时限制可访问来源。不建议直接让 Waitress 对外：它没有 TLS、没有请求限流与 WAF、静态文件处理也弱，"
  "应当在其前面加 Nginx/IIS 反向代理，只把代理端口暴露给局域网。")

# ------------------------------------------------------------------ 十、自评
h1("十、检查点自评")
h2("实验五")
table(
    ["检查点", "要求", "自评"],
    [
        ["1", "浏览器能访问欢迎页，终端能连接数据库", "通过"],
        ["2", "目录结构建立完成，文件位置正确", "通过"],
        ["3", "配置与扩展对象完成，连接串包含 +psycopg", "通过"],
        ["4", "启动后首页可见，终端无报错", "通过"],
        ["5", "迁移成功，表结构、字段与约束正确", "通过"],
        ["6", "首页正常显示，导航栏可见", "通过"],
        ["7~10", "列表/新增/编辑/删除四页面与数据库一致", "通过"],
        ["11", "两类错误均有友好提示，无框架默认错误页", "通过"],
    ],
    widths=[2.0, 11.0, 5.4],
)
h2("实验六")
table(
    ["检查点", "要求", "自评"],
    [
        ["1", "首页数字与 pgAdmin 中 COUNT(*) 一致", "通过"],
        ["2", "关联录入页可添加样本并在详情页展示", "通过"],
        ["3", "五个查询页结果正确、条件回填、空结果有提示、无 text()", "通过"],
        ["4", "CSV 下载中文文件名与内容正常", "通过"],
        ["5", "图表正常渲染，空数据有提示", "通过"],
        ["6", "分页正常、翻页保留筛选条件、非法页码不报错", "通过"],
    ],
    widths=[2.0, 11.0, 5.4],
)
h2("实验七")
table(
    ["检查点", "要求", "自评"],
    [
        ["1", "用户表结构正确，密码为哈希值", "通过"],
        ["2", "未登录跳登录页，登录后跳回原页，登出后再访问重新跳转", "通过"],
        ["3", "访客访问新增/删除返回 403，未登录跳登录页", "通过"],
        ["4", "三种角色下按钮显示符合权限边界", "通过"],
        ["5", "管理员可改他人角色，录入员/访客访问用户管理返回 403", "通过"],
        ["6", "默认账号可登录，401/403 页正常显示", "通过"],
    ],
    widths=[2.0, 11.0, 5.4],
)
h2("实验八")
table(
    ["检查点", "要求", "自评"],
    [
        ["1", "部署前四项检查全部通过", "通过"],
        ["2", "Waitress 启动后 8080 端口功能与开发模式一致", "通过"],
        ["3", "生产配置生效，错误页不含调试信息", "通过"],
        ["4", "启动脚本可正常启动网站", "通过"],
        ["5", "注册为 Windows 服务（可选）", "未做（可选项），步骤已写入 README"],
        ["6", "部署验证七项逐项记录", "6 项通过、1 项不适用（备份模块未实现）"],
        ["7", "部署说明文档完整", "通过（README.md）"],
    ],
    widths=[2.0, 11.0, 5.4],
)
p("附：端到端冒烟测试（tests/smoke_test.py）共 40 项断言，覆盖未登录跳转、CSRF 令牌、登录、分页与非法页码、"
  "新增/编辑/删除、约束冲突、表单校验、五个查询、空结果、条件回填、CSV 响应头、三角色权限、404 页，全部 PASS。")

DOCUMENT.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(DOCUMENT.paragraphs), "tables:", len(DOCUMENT.tables))
