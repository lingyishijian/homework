"""端到端冒烟测试：用 Flask 测试客户端跑一遍实验五~七的关键路径。

用法（项目根目录）：
    $env:DATABASE_URL = "postgresql+psycopg://postgres:密码@127.0.0.1:5432/biomed_test"
    .venv\\Scripts\\python.exe tests\\smoke_test.py

注意：脚本会 drop_all/create_all，请指向测试库，不要指向实验库。
"""

import os
import sys

sys.path.insert(0, os.path.abspath("."))

from myflaskapp import create_app  # noqa: E402
from myflaskapp.extensions import db  # noqa: E402
from myflaskapp.models import Donor, Sample, User  # noqa: E402

FAILED = []


def check(name, cond, extra=""):
    status = "PASS" if cond else "FAIL"
    if not cond:
        FAILED.append(name)
    print(f"[{status}] {name}" + (f"  {extra}" if extra else ""))


app = create_app("development")
_uri = app.config["SQLALCHEMY_DATABASE_URI"]
if "demo.sqlite3" in _uri or "class_flsak" in _uri:
    raise SystemExit(
        "拒绝运行：本脚本会 drop_all()，不能指向演示库或实验库。\n"
        "请先把 DATABASE_URL 指向一个测试库，例如：\n"
        "  $env:DATABASE_URL='postgresql+psycopg://postgres:密码@127.0.0.1:5432/biomed_test'"
    )
app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, SERVER_NAME="localhost")

with app.app_context():
    db.drop_all()
    db.create_all()
    for name, pw, role in [
        ("admin", "admin123", "admin"),
        ("technician", "tech123", "technician"),
        ("viewer", "viewer123", "viewer"),
    ]:
        u = User(username=name, role=role)
        u.set_password(pw)
        db.session.add(u)
    d = Donor(code="D001", name="张伟", gender="男", age=45, disease_type="2型糖尿病")
    d.samples = [Sample(sample_type="血清", volume_ml=2.5), Sample(sample_type="全血", volume_ml=1.0)]
    db.session.add(d)
    for i in range(2, 14):
        db.session.add(
            Donor(code=f"D{i:03d}", name=f"测试{i}", gender="女", age=30 + i, disease_type="高血压")
        )
    db.session.commit()


def login(client, username, password):
    return client.post(
        "/login", data={"username": username, "password": password}, follow_redirects=True
    )


with app.test_client() as c:
    # 未登录
    r = c.get("/donor/")
    check(
        "未登录访问供体列表 -> 302 跳登录",
        r.status_code == 302 and "/login" in r.headers["Location"],
        r.headers.get("Location", ""),
    )

    # 登录页含 CSRF 令牌（用开启 CSRF 的应用实例检查）
    csrf_app = create_app("development")
    csrf_app.config.update(TESTING=True, SERVER_NAME="localhost")
    with csrf_app.test_client() as cc:
        r = cc.get("/login")
        check("登录页渲染且含 csrf_token 字段", r.status_code == 200 and b'name="csrf_token"' in r.data)

    # 管理员登录
    r = login(c, "admin", "admin123")
    check("管理员登录成功", r.status_code == 200 and "欢迎回来".encode() in r.data)

    r = c.get("/")
    check("概览页 200 且统计数字正确", r.status_code == 200 and b"13" in r.data and b"2" in r.data)

    r = c.get("/donor/")
    check("供体列表 200、分页显示总页数", r.status_code == 200 and "第 1 / 2 页".encode() in r.data)
    check("列表页含 CSRF 令牌", b"csrf_token" in r.data)

    r = c.get("/donor/?page=2")
    check("翻页到第 2 页正常", r.status_code == 200 and "第 2 / 2 页".encode() in r.data)

    r = c.get("/donor/?page=99", follow_redirects=False)
    check(
        "非法页码兜底（99 页 -> 重定向到末页）",
        r.status_code == 302 and "page=2" in r.headers["Location"],
        r.headers.get("Location", ""),
    )

    r = c.get("/donor/?page=-5")
    check("负数页码回退到第 1 页", r.status_code == 200)

    r = c.post(
        "/donor/add",
        data={"code": "D100", "name": "新供体", "gender": "女", "age": 28, "disease_type": "甲状腺结节"},
        follow_redirects=True,
    )
    check("新增供体成功", r.status_code == 200 and "添加成功".encode() in r.data)

    r = c.post(
        "/donor/add",
        data={"code": "D100", "name": "重复编号", "gender": "男", "age": 30, "disease_type": "高血压"},
        follow_redirects=True,
    )
    check(
        "重复编号给出友好提示而非 500",
        r.status_code == 200
        and "供体编号已存在".encode() in r.data
        and "保存失败".encode() in r.data,
    )

    r = c.post(
        "/donor/add",
        data={"code": "", "name": "", "gender": "男", "age": 30, "disease_type": ""},
        follow_redirects=True,
    )
    check(
        "必填字段留空显示字段级错误",
        r.status_code == 200 and "姓名不能为空".encode() in r.data and "疾病类型不能为空".encode() in r.data,
    )

    with app.app_context():
        new_id = db.session.scalar(db.select(Donor.id).where(Donor.code == "D100"))

    r = c.post(
        f"/donor/{new_id}/edit",
        data={"code": "D100", "name": "改名后", "gender": "女", "age": 29, "disease_type": "甲状腺结节"},
        follow_redirects=True,
    )
    check("编辑供体成功", r.status_code == 200 and "已更新".encode() in r.data)

    r = c.get(f"/donor/{new_id}")
    check("详情页 200", r.status_code == 200)

    r = c.post(
        "/sample/add",
        data={"donor_id": new_id, "sample_type": "血浆", "volume_ml": 3, "storage_location": "液氮罐-2-B1"},
        follow_redirects=True,
    )
    check(
        "为供体添加样本成功",
        r.status_code == 200 and "已为供体添加样本".encode() in r.data and "血浆".encode() in r.data,
    )

    for path, name in [
        ("/queries/q1?disease_type=高血压", "查询一 单表条件查询"),
        ("/queries/q2?join_type=outer", "查询二 外连接查询"),
        ("/queries/q3", "查询三 分组统计"),
        ("/queries/q4?min_count=2", "查询四 HAVING 查询"),
        ("/queries/q5?code=D001", "查询五 嵌套查询"),
        ("/queries/chart", "图表页"),
    ]:
        r = c.get(path)
        check(f"{name} 200", r.status_code == 200, f"{r.status_code}")

    r = c.get("/queries/q1?disease_type=不存在的病")
    check("空结果显示“暂无符合条件的数据”", "暂无符合条件的数据".encode() in r.data)

    r = c.get("/queries/q1?disease_type=高血压")
    check("查询条件回填到 select", "selected".encode() in r.data)

    r = c.get("/queries/q1/export?disease_type=高血压")
    cd = r.headers.get("Content-Disposition", "")
    check("CSV 导出 200", r.status_code == 200)
    check("CSV 头含 RFC 8187 filename*", "filename*=UTF-8''" in cd, cd)
    check("CSV 含 BOM 与中文表头", r.data.startswith("\ufeff".encode()) and "供体编号".encode() in r.data)

    r = c.get("/users")
    check("管理员可进入用户管理页", r.status_code == 200 and "用户管理".encode() in r.data)

    r = c.post(f"/donor/{new_id}/delete", follow_redirects=True)
    check("管理员删除供体成功", r.status_code == 200 and "已删除".encode() in r.data)

with app.test_client() as c:
    login(c, "technician", "tech123")
    r = c.get("/donor/")
    check("录入员可查看列表", r.status_code == 200)
    check("录入员看得到新增按钮", "新增供体".encode() in r.data)
    check("录入员看不到删除按钮", "删除".encode() not in r.data)
    r = c.get("/donor/1/delete")
    check("录入员 GET 删除路由 -> 405（只允许 POST）", r.status_code == 405, str(r.status_code))
    r = c.post("/donor/1/delete")
    check("录入员 POST 删除 -> 403", r.status_code == 403, str(r.status_code))
    r = c.get("/users")
    check("录入员访问用户管理 -> 403", r.status_code == 403, str(r.status_code))

with app.test_client() as c:
    login(c, "viewer", "viewer123")
    r = c.get("/donor/")
    check("访客可查看列表", r.status_code == 200)
    check(
        "访客看不到新增/编辑/删除入口",
        "新增供体".encode() not in r.data and "编辑".encode() not in r.data,
    )
    r = c.get("/donor/add")
    check("访客访问新增 -> 403", r.status_code == 403, str(r.status_code))
    r = c.post("/sample/add", data={"donor_id": 1, "sample_type": "血清"})
    check("访客访问添加样本 -> 403", r.status_code == 403, str(r.status_code))
    r = c.get("/users")
    check("访客访问用户管理 -> 403", r.status_code == 403)

with app.test_client() as c:
    r = c.get("/no-such-page")
    check("404 自定义页", r.status_code == 404 and "页面不存在".encode() in r.data)

print()
if FAILED:
    print("FAILED:", len(FAILED))
    for f in FAILED:
        print(" -", f)
    sys.exit(1)
print("ALL PASSED")
