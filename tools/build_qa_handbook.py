"""生成《网站检查 · 答辩问答手册》docx。"""

import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "检查应对手册-老师现场提问怎么答.docx")

BODY = "宋体"
HEAD = "黑体"
MONO = "Consolas"


def set_font(run, name):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = rPr.makeelement(qn("w:rFonts"), {})
        rPr.append(rFonts)
    for attr in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        rFonts.set(qn(attr), name)


doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = BODY
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY)
normal.paragraph_format.line_spacing = 1.4
normal.paragraph_format.space_after = Pt(3)

for name, size in (("Heading 1", 15), ("Heading 2", 12), ("Heading 3", 11)):
    st = doc.styles[name]
    st.font.name = HEAD
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor(0x1D, 0x3D, 0x5C)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), HEAD)
    st.paragraph_format.space_before = Pt(10)
    st.paragraph_format.space_after = Pt(4)


def h1(t):
    p = doc.add_heading(t, level=1)
    for r in p.runs:
        set_font(r, HEAD)


def h2(t):
    p = doc.add_heading(t, level=2)
    for r in p.runs:
        set_font(r, HEAD)


def p(t, bold=False):
    para = doc.add_paragraph()
    para.paragraph_format.first_line_indent = Pt(21)
    r = para.add_run(t)
    r.bold = bold
    set_font(r, BODY)


def qa(question, answer, tip=None):
    """问题加粗，答案正文，可选一句“加分点”。"""
    para = doc.add_paragraph()
    para.paragraph_format.space_before = Pt(6)
    r = para.add_run("Q：" + question)
    r.bold = True
    r.font.size = Pt(10.5)
    set_font(r, BODY)

    para = doc.add_paragraph()
    para.paragraph_format.left_indent = Pt(14)
    r = para.add_run("A：" + answer)
    set_font(r, BODY)
    if tip:
        para = doc.add_paragraph()
        para.paragraph_format.left_indent = Pt(14)
        r = para.add_run("＋ 可以补一句：" + tip)
        r.italic = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x1D, 0x6F, 0xB8)
        set_font(r, BODY)


def bullet(t):
    para = doc.add_paragraph(style="List Bullet")
    r = para.add_run(t)
    set_font(r, BODY)


def code(t):
    para = doc.add_paragraph()
    para.paragraph_format.left_indent = Cm(0.5)
    r = para.add_run(t)
    r.font.name = MONO
    r.font.size = Pt(8.5)
    shading = para._p.get_or_add_pPr().makeelement(qn("w:shd"), {})
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:fill"), "F2F4F7")
    para._p.get_or_add_pPr().append(shading)


def table(headers, rows, widths=None, size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        para = cell.paragraphs[0]
        run = para.add_run(h)
        run.bold = True
        run.font.size = Pt(size)
        set_font(run, HEAD)
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v))
            run.font.size = Pt(size)
            set_font(run, BODY)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ------------------------------------------------------------------ 标题
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("生物样本库管理系统 · 老师现场检查问答手册")
r.bold = True
r.font.size = Pt(18)
set_font(r, HEAD)

s = doc.add_paragraph()
s.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = s.add_run("实验五 ~ 实验八 · 一句话答案 + 加分点 · 2026 年 12 月")
r.font.size = Pt(10.5)
r.font.color.rgb = RGBColor(0x55, 0x5F, 0x6D)
set_font(r, BODY)

# ------------------------------------------------------------------ 一、开场
h1("一、检查前 5 分钟：把这些准备好")

table(
    ["要准备的东西", "具体做法"],
    [
        ["启动网站", "在 E:\\flasks 下执行：.venv\\Scripts\\python.exe run.py，浏览器开 http://127.0.0.1:5000"],
        ["三个账号", "admin/admin123（管理员）、technician/tech123（录入员）、viewer/viewer123（访客）"],
        ["备份现有数据", "把 db\\demo.sqlite3 复制一份，改坏了随时换回来"],
        ["留一个终端窗口", "老师让改代码/重启时，就用这个窗口，命令提前敲熟练"],
        ["报告与 README", "docs\\实验五~八-实验报告.docx（各一份）、README.md 打开放在旁边"],
        ["心里有数的一句话", "“这是 Flask + SQLAlchemy 做的生物样本库系统，供体、样本、用户三张表，五个蓝图。”"],
    ],
    widths=[4.0, 13.0],
)

h2("如果老师问“数据库怎么跑起来了”，先确认当前用的是哪个库")
p("现在项目默认用随项目提交的 SQLite 演示库（db/demo.sqlite3）；PostgreSQL 版的数据备份在 db/class_flsak.sql。"
  "被问到时照实说，见后面 A 组第 8 题的标准答法——这题答得诚实反而加分。")

# ------------------------------------------------------------------ 二、演示动线
h1("二、现场演示动线（3 分钟走完，顺序别乱）")
table(
    ["步骤", "点哪里", "边点边说的那句话"],
    [
        ["1", "首页 /", "这页是数据概览，三个数字分别是 donor、sample、app_user 三张表的 COUNT(*)，下面按疾病类型分组统计前 5 名。"],
        ["2", "供体管理 → 选“2型糖尿病” → 查询", "这是单表条件查询，条件通过 URL 参数传，刷新不丢；列表还带分页，每页 10 条。"],
        ["3", "翻到第 2 页", "翻页链接带着筛选参数，所以条件不会丢；页码乱填会兜底，不会报错。"],
        ["4", "新增供体 → 什么都不填直接保存", "服务端校验，必填字段下面会出红字提示，页面停在表单页，输入不丢。"],
        ["5", "编号填 D001，其他随便填，保存", "这是唯一约束冲突：数据库抛 IntegrityError，我在路由里捕获、回滚会话，然后给友好提示，不是 500 错误页。"],
        ["6", "回到列表 → 点姓名进详情 → 添加样本 → 保存", "供体和样本是一对多，下拉框的供体选项是 ORM 从库里动态查的；保存后回到详情页能看到新样本。"],
        ["7", "查询统计 → 五个页面各点一下", "单表条件、多表连接（可切内/外连接）、分组统计、HAVING、子查询，全部用 SQLAlchemy 的 select() 构造，没有手写 SQL。"],
        ["8", "查询一 → 导出 CSV", "中文文件名用 RFC 8187 的 filename*=UTF-8'' 编码，内容加了 UTF-8 BOM，Excel 打开不乱码。"],
        ["9", "统计图表", "后端出 labels 和 values，模板用 tojson 传，前端 Chart.js 画柱状图；没数据时显示“暂无数据”。"],
        ["10", "退出 → 用 viewer 登录 → 打开供体列表", "访客只读：新增、编辑、删除按钮都不渲染。"],
        ["11", "地址栏直接敲 /donor/add", "这就是关键点：前端隐藏不够，路由上也加了角色校验，所以返回 403 自定义页。"],
        ["12", "用 admin 登录 → 用户管理", "只有管理员能进；可以改别人角色、重置别人密码，但不能改自己的，防止把最后一个管理员降级。"],
    ],
    widths=[1.2, 5.4, 10.4],
)

# ------------------------------------------------------------------ 三、问答
h1("三、老师可能问的问题（按他会问的顺序排）")

h2("A. 数据库与建模")
qa("你建了几张表？为什么这么设计？",
   "三张：donor 供体、sample 样本、app_user 用户。供体是样本的来源，一个供体可以有多份样本，所以 sample 用外键挂在 "
   "donor 上，一对多；用户表独立，只负责登录和权限，不跟业务表耦合。")
qa("主键为什么用自增整数？业务编号呢？",
   "主键用自增 id，稳定、索引友好，不跟着业务变。业务上的“供体编号”单独放在 code 字段，设了唯一约束——"
   "编号是人工录入的，可能录错、可能调整，不能拿来当主键。")
qa("唯一约束和 NOT NULL 分别建在哪？怎么体现？",
   "唯一约束在 donor.code（数据库里是唯一索引，PostgreSQL 里约束名 donor_code_key）和 app_user.username；"
   "NOT NULL 有 donor 的 code/name/gender/disease_type，sample 的 donor_id/sample_type，app_user 的 username/password_hash/role。"
   "age 和 volume_ml 允许空，因为真实数据里年龄、体积经常缺。")
qa("删除供体时，它下面的样本怎么办？",
   "不会留孤儿数据：外键上写了 ON DELETE CASCADE，ORM 关系上也配了 cascade=\"all, delete-orphan\"，"
   "删供体时样本一起删。删之前页面有 confirm 二次确认。")
qa("模型改了怎么同步到数据库？迁移和直接建表有什么区别？",
   "改完模型执行 flask db migrate 生成差异脚本，再 flask db upgrade 执行；migrations/versions 里是版本脚本，"
   "数据库里 alembic_version 记录当前版本。直接 create_all 不记录版本、不能回滚，换台机器结构就对不上，"
   "迁移脚本可以重放、可以回退。")
qa("为什么年龄存整数，不存出生日期？",
   "实验要求字段控制在 4~6 个，存年龄够用。严格说应该存 birth_date，展示时再算年龄，这样不会随时间过期——"
   "这是这个设计已知的取舍，如果要改，加一列出生日期、把年龄变成计算属性就行。")
qa("现在跑的到底是 PostgreSQL 还是 SQLite？",
   "实验过程用的是 PostgreSQL 19（实验库 class_flsak），db/class_flsak.sql 就是那时候导出的完整备份，"
   "db/restore_postgres.ps1 能一键还原。但这台机器上 PostgreSQL 服务现在是禁用状态，为了保证现场能直接打开，"
   "演示用的是同一套模型、同一批数据生成的 SQLite 库 db/demo.sqlite3。代码层面换库只是 .env 里 DATABASE_URL 改一行，"
   "ORM 代码一行都不用动。",
   "这正好说明 ORM 的价值：业务代码不绑定具体数据库。")

h2("B. 增删改查与约束")
qa("新增一条供体的完整流程是什么？",
   "页面 POST 表单 → 全局 CSRF 校验 → WTForms 的 validate_on_submit 做服务端校验（非空、长度、年龄范围）→ "
   "构造 Donor 对象 → commit → flash 提示 → redirect 回列表页。用重定向（PRG 模式）是为了防止刷新重复提交。")
qa("重复编号为什么不是报 500 错误页？",
   "commit 时数据库抛 IntegrityError，我在路由里 try/except 捕获它，先 rollback，再把错误挂到 form.code.errors 上，"
   "同时 flash 一条“保存失败：供体编号重复”，返回表单页。用户看到的是字段下方的红字，不是框架错误页。")
qa("捕获异常后为什么必须先 rollback？",
   "commit 失败后 Session 进入“需要回滚”的失效状态，事务在数据库那边也中止了；不回滚的话，后面任何查询都会抛 "
   "PendingRollbackError。rollback 把事务结束掉、连接释放，会话才能继续用。")
qa("删除为什么用 POST？模板里怎么写的？",
   "GET 应该是安全的、幂等的，浏览器预取、爬虫、刷新、历史回退都可能重复触发删除。所以删除做成 POST 表单，"
   "里面带 csrf_token 隐藏域，按钮加 onsubmit 的 confirm 确认；路由只接受 POST，用 GET 访问返回 405。")
qa("编辑页面怎么把原来的数据带出来？",
   "用 DonorForm(obj=donor)，WTForms 会按字段名从对象上取值回填；提交后再把表单值赋回对象、commit。")
qa("校验在前端还是后端？",
   "以服务端为准，WTForms 在服务端做；模板里加了 novalidate，就是故意不走浏览器原生校验，保证“服务端校验”这一条。")

h2("C. 查询与统计")
table(
    ["页面", "查询类型", "关键 ORM 写法"],
    [
        ["查询一 /queries/q1", "单表条件查询", "select(Donor).where(Donor.disease_type == 值, Donor.gender == 值)"],
        ["查询二 /queries/q2", "多表连接查询", "select(...).join(Donor, Sample.donor_id == Donor.id) 或 .join(..., isouter=True)"],
        ["查询三 /queries/q3", "分组统计", "select(Donor.disease_type, func.count(Sample.id)).group_by(...).order_by(count desc)"],
        ["查询四 /queries/q4", "带 HAVING 的分组", ".group_by(...).having(func.count(Sample.id) >= 阈值)"],
        ["查询五 /queries/q5", "嵌套查询", "Donor.id.in_(select(Donor.id).where(Donor.disease_type == 目标病种))"],
    ],
    widths=[4.2, 3.2, 9.6],
)
qa("内连接和外连接有什么区别？你的页面怎么体现？",
   "内连接只保留两边都匹配的行，外连接（isouter=True）会把没有样本的供体也留着，样本字段是 NULL，页面显示成“—”。"
   "查询二顶上有个下拉框可以切换内/外连接，切过去就能看到差别。要判断用哪个，就看“没有子记录的父记录要不要显示”。")
qa("where 和 having 有什么区别？",
   "where 在分组之前过滤行，不能引用聚合函数；having 在 group by 之后过滤分组，可以引用 count 这类聚合。"
   "查询四的“样本数 ≥ 阈值”只能写 having，查询一的“疾病类型等于某值”用 where。")
qa("有没有偷偷用原生 SQL？",
   "没有，五个查询全部是 select() 构造的，代码里搜不到 text() 和字符串拼接 SQL。")
qa("分页怎么做的？翻页为什么筛选条件还在？",
   "用 Flask-SQLAlchemy 的 db.paginate()，每页 10 条；页码非法会兜底（非数字、负数回第 1 页，超过总页数回最后一页）。"
   "翻页链接是 url_for 生成的，显式带了 disease_type 和 q 两个参数，所以条件不会丢。")
qa("CSV 的中文文件名怎么处理的？",
   "响应头按 RFC 8187 写 filename*=UTF-8'' 加百分号编码，同时保留一个 ASCII 的 filename=export.csv 兜底；"
   "内容前面加 UTF-8 BOM，这样 Excel 打开中文不乱码。")
qa("图表的数据怎么传到前端？",
   "后端用 ORM 做分组统计，把结果拆成 labels 和 values 传给模板，模板用 |tojson 过滤器转成 JSON 塞进 script，"
   "Chart.js 在 canvas 上画柱状图。没有手拼 JSON 字符串，避免转义漏洞。")

h2("D. 登录与权限（最容易被追问的一组）")
table(
    ["角色", "账号", "查看", "新增/编辑", "删除", "用户管理"],
    [
        ["管理员 admin", "admin / admin123", "✓", "✓", "✓", "✓"],
        ["录入员 technician", "technician / tech123", "✓", "✓", "✗", "✗"],
        ["访客 viewer", "viewer / viewer123", "✓", "✗", "✗", "✗"],
    ],
    widths=[4.2, 4.6, 2.0, 2.8, 2.0, 2.6],
)
qa("认证和授权分别是什么？你各用在哪？",
   "认证解决“你是谁”，由 auth 蓝图、Flask-Login 的会话和 werkzeug 的密码哈希实现；"
   "授权解决“你能做什么”，由 role_required 装饰器在路由层拦、模板里按角色条件渲染。")
qa("只在模板里隐藏按钮行不行？",
   "不行。按钮只是界面上看不见，路由还在，用 curl 或者直接敲地址就能越权。所以两层都做了："
   "模板隐藏 + 路由上的 role_required。老师您可以现在用访客账号直接访问 /donor/add，会返回 403。")
qa("未登录访问受保护页面，返回的是什么？",
   "302 跳到登录页，地址带上 next 参数；登录成功后再跳回原来的页面。role_required 里先判断是否登录，"
   "未登录走 Flask-Login 的 unauthorized()，已登录但角色不对才 abort(403)。")
qa("为什么先判断登录再判断角色？写反了会怎样？",
   "写反的话，未登录用户还没有角色，访问 current_user.role 会直接报 AttributeError 变成 500，"
   "或者被误判成无权访问返回 403，用户连登录入口都找不到。")
qa("密码怎么存的？能看到明文吗？",
   "只存哈希，werkzeug.security 的 generate_password_hash，默认 scrypt 加随机盐；校验用 check_password_hash。"
   "数据库里 password_hash 那列是一长串哈希，看不到明文。")
qa("登录失败为什么只提示“用户名或密码错误”？",
   "统一提示，不区分“用户不存在”和“密码错误”，否则别人可以靠提示差异枚举出系统里有哪些账号。")
qa("管理员改了别人的角色，那个人已经登录的会话怎么办？",
   "角色是每次请求从数据库读的，所以下一个请求就按新角色生效。如果要立刻踢下线，得再加强制重新登录的机制，"
   "比如 Flask-Login 的 session_protection 或者给用户加一个 session 版本号——这部分我没做，是个可改进点。",
   "主动说出没做的部分，比被问出来强。")

h2("E. 部署与安全")
qa("为什么生产环境不用 Flask 自带的服务器？Waitress 好在哪？",
   "自带的那个是调试用的，单进程、性能差，调试模式还带 Werkzeug 调试器，能执行任意代码，不能对外。"
   "Waitress 是纯 Python 的多线程 WSGI 服务器，Windows 上不用编译，我实测过 8080 端口启动、功能和开发模式一致。")
qa("调试模式怎么关的？关了之后报错会露堆栈吗？",
   "ProductionConfig 里 DEBUG=False，另外注册了 404/500 自定义错误页。我专门试过访问不存在的地址，"
   "返回 404 页面，页面里没有 Traceback 也没有 Werkzeug Debugger 字样。")
qa("数据库密码和密钥放在哪？会不会泄露？",
   "放 .env 和系统环境变量里，代码里没有明文。.env 在 .gitignore 里，打包脚本也把它排除掉了；"
   "提交包里只有 .env.example 模板。生产上应该用系统环境变量或凭据管理器注入。")
qa("服务注册成 Windows 服务了吗？",
   "这一步是指导书里的可选项，我没在本机装 NSSM，但步骤写在 README 里了：Path 指向 waitress-serve.exe，"
   "启动目录是项目根，参数是 --host 127.0.0.1 --port 8080 --call run:create_app。")
qa("如果局域网别的机器要访问，怎么改？",
   "监听地址改 0.0.0.0，防火墙放行端口；但不能直接把 Waitress 暴露出去，它没有 TLS 也没有限流，"
   "标准做法是前面加 Nginx 或 IIS 做反向代理。")

h2("F. 代码结构（老师翻代码时会问）")
qa("为什么扩展对象要单独放一个文件？",
   "模型、蓝图、CLI 都要用 db，如果它们反过来从应用工厂 import，就和工厂 import 模型形成循环导入。"
   "extensions.py 只创建不绑定，谁都可以 import，工厂里再 init_app，同时也方便一个进程创建多个应用实例。")
qa("蓝图是怎么划分的？",
   "按功能分五个：main（首页概览）、auth（登录/用户管理）、donor（供体 CRUD）、sample（样本录入）、queries（查询/导出/图表），"
   "每个蓝图有自己的 url_prefix，模板统一放在包里的 templates 目录。")
qa("模板继承怎么用的？",
   "base.html 是母版，里面有导航栏、flash 消息区、内容占位块和 scripts 块；每个页面 extends base.html，"
   "只写自己那块 content，图表页再往 scripts 块里塞 Chart.js。")
qa("这个项目里你觉得最难/最满意的地方？",
   "约束冲突那块：一开始直接 500，后来搞明白要捕获 IntegrityError、先 rollback 再回填字段错误。"
   "另外查询页和 CSV 导出共用同一个 stmt 函数，页面显示什么、导出就是什么，不会出现两套 SQL 不一致。")
qa("还有什么没做完？",
   "数据库备份/恢复模块没做、编辑没有乐观锁（两个人同时改会互相覆盖）、测试只有冒烟测试没有单元测试、"
   "日志也没接。这些在报告的“问题与改进”里都写了。")

# ------------------------------------------------------------------ 四、现场改
h1("四、如果老师让你“现场改一点东西”")
p("不用真改完，边敲边说思路就行；下面四条是最可能被点到的，命令提前背一下。")

h2("1. 给供体加一个字段（比如联系电话）")
code(
    "# 1) models.py 的 Donor 里加一行\n"
    "phone = db.Column(db.String(20))\n\n"
    "# 2) 生成并执行迁移\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app db migrate -m \"add phone to donor\"\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app db upgrade\n\n"
    "# 3) forms.py 加 StringField，donor/form.html 加输入框，列表/详情按需显示"
)

h2("2. 加第六个查询页")
code(
    "# queries/routes.py\n"
    "@bp.route(\"/q6\")\n"
    "@login_required\n"
    "def q6():\n"
    "    # 例：按性别统计供体数\n"
    "    rows = db.session.execute(\n"
    "        select(Donor.gender, func.count(Donor.id)).group_by(Donor.gender)\n"
    "    ).all()\n"
    "    return render_template(\"queries/q6.html\", rows=rows)\n\n"
    "# 再复制 queries/q3.html 改成 q6.html，导航里加个链接"
)

h2("3. 把“访客”改成可以编辑")
code(
    "# models.py：can_edit 里加上 viewer\n"
    "@property\n"
    "def can_edit(self):\n"
    "    return self.role in (\"admin\", \"technician\", \"viewer\")\n\n"
    "# donor/routes.py、sample/routes.py：新增/编辑装饰器加上 viewer\n"
    "@role_required(\"admin\", \"technician\", \"viewer\")\n\n"
    "# 说完补一句：权限放开要同时改前端判断和后端装饰器，只改一处会不一致"
)

h2("4. 把数据清空重来 / 恢复演示数据")
code(
    "Remove-Item db\\demo.sqlite3\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app init-db\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app init-admin\n"
    ".venv\\Scripts\\python.exe -m flask --app run:create_app seed-demo"
)

# ------------------------------------------------------------------ 五、坑
h1("五、三个千万别踩的坑")
table(
    ["别说 / 别做", "为什么", "正确说法"],
    [
        ["“数据库用的是 PostgreSQL”，但屏幕上是 SQLite 在跑",
         "老师让你打开 .env 或终端看连接串，当场就露馅",
         "“实验用 PostgreSQL 做的，备份在 db/class_flsak.sql；这台机器服务被禁用了，现在跑的是同模型同数据的 SQLite 版”"],
        ["“密码是加密存的”",
         "加密可逆，哈希不可逆，概念不一样",
         "“存的是哈希（scrypt 加盐），不可逆，校验时比对哈希”"],
        ["“这个能扛很多并发”",
         "开发服务器 / Waitress 单机单进程，说大了被追问就下不来台",
         "“这是课程实验规模，生产上要加反向代理、多进程和连接池”"],
    ],
    widths=[5.4, 5.6, 6.0],
)

# ------------------------------------------------------------------ 六、应急
h1("六、应急命令（出问题 30 秒内救回来）")
table(
    ["症状", "怎么救"],
    [
        ["页面打不开 / 终端关了", "cd E:\\flasks 后执行 .venv\\Scripts\\python.exe run.py；端口被占就改 run.py 里的 5000 为 5001"],
        ["500 错误", "看终端最后几行 traceback；多半是数据库文件被占用或迁移没执行，关掉多余进程重开"],
        ["数据被改乱了", "把备份的 db\\demo.sqlite3 覆盖回去，重启服务"],
        ["忘了管理员密码", ".venv\\Scripts\\python.exe -m flask --app run:create_app init-admin 会跳过已存在账号；直接改库更稳：用 Python 一行 set_password 后 commit"],
        ["想切回 PostgreSQL", "启动 postgresql-x64-19 服务（需要管理员），把 .env 里 DATABASE_URL 那行取消注释，重启网站"],
        ["老师要看表结构", "打开 db\\class_flsak.sql 搜 CREATE TABLE，或用 pgAdmin/psql 看；报告的“三、数据库设计”章节也有完整表格"],
    ],
    widths=[5.0, 12.0],
)

h1("七、一分钟版本（紧张时只看这一页）")
bullet("三张表：donor / sample / app_user；一个供体多个样本，外键级联。")
bullet("五个蓝图：main、auth、donor、sample、queries；应用工厂装配，扩展对象单独放避免循环导入。")
bullet("CRUD 全有，删除走 POST + CSRF + confirm；唯一约束冲突被捕获，先 rollback 再提示。")
bullet("五个查询全用 ORM：where、join（内/外）、group_by、having、in_(子查询)，没有 text()。")
bullet("CSV 用 RFC 8187 中文文件名 + BOM；图表用 tojson 传数据给 Chart.js。")
bullet("三种角色，路由层装饰器 + 模板层隐藏，两层都做；未登录 302 跳登录，登录了没权限 403。")
bullet("密码只存哈希；密钥和连接串走环境变量；生产用 Waitress，DEBUG=False，错误页不露堆栈。")

doc.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
