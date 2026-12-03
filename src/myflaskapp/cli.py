"""命令行命令：初始化管理员、生成演示数据。

用法（在项目根目录、激活虚拟环境后）：

    flask --app run:create_app init-db     # 建表（开发期也可以直接用迁移）
    flask --app run:create_app init-admin  # 建默认账号
    flask --app run:create_app seed-demo   # 生成演示数据
"""

from datetime import date, timedelta
import random

import click
from flask.cli import with_appcontext
from sqlalchemy import func, select

from .extensions import db
from .models import Donor, Sample, User

DEFAULT_USERS = [
    ("admin", "admin123", "admin"),
    ("technician", "tech123", "technician"),
    ("viewer", "viewer123", "viewer"),
]

DEMO_DONORS = [
    ("D001", "张伟", "男", 45, "2型糖尿病"),
    ("D002", "李娜", "女", 38, "乳腺癌"),
    ("D003", "王强", "男", 52, "高血压"),
    ("D004", "刘敏", "女", 29, "甲状腺结节"),
    ("D005", "陈杰", "男", 61, "2型糖尿病"),
    ("D006", "杨帆", "女", 34, "乳腺癌"),
    ("D007", "赵磊", "男", 47, "冠心病"),
    ("D008", "周静", "女", 41, "高血压"),
    ("D009", "吴涛", "男", 56, "慢性肾病"),
    ("D010", "郑雪", "女", 33, "甲状腺结节"),
    ("D011", "孙鹏", "男", 44, "2型糖尿病"),
    ("D012", "马丽", "女", 50, "冠心病"),
]

SAMPLE_TYPES = ["全血", "血清", "血浆", "组织"]


def register_cli(app) -> None:
    app.cli.add_command(init_admin)
    app.cli.add_command(seed_demo)
    app.cli.add_command(init_db)


@click.command("init-admin")
@with_appcontext
def init_admin() -> None:
    """创建三个默认账号（已存在则跳过）。"""
    created = []
    for username, password, role in DEFAULT_USERS:
        exists = db.session.scalar(select(User).where(User.username == username))
        if exists:
            continue
        user = User(username=username, role=role)
        user.set_password(password)
        db.session.add(user)
        created.append(f"{username}/{password}（{role}）")
    db.session.commit()
    if created:
        click.echo("已创建账号：" + "，".join(created))
    else:
        click.echo("默认账号已存在，未做修改")


@click.command("seed-demo")
@with_appcontext
def seed_demo() -> None:
    """生成供体与样本演示数据（表非空时跳过）。"""
    existing = db.session.scalar(select(func.count()).select_from(Donor)) or 0
    if existing:
        click.echo(f"donor 表已有 {existing} 条记录，跳过演示数据生成")
        return

    random.seed(2026)
    donors = []
    for idx, (code, name, gender, age, disease) in enumerate(DEMO_DONORS):
        donor = Donor(code=code, name=name, gender=gender, age=age, disease_type=disease)
        donor.samples = [
            Sample(
                sample_type=random.choice(SAMPLE_TYPES),
                volume_ml=round(random.uniform(0.5, 5.0), 2),
                collected_on=date(2026, 1, 1) + timedelta(days=idx * 7),
                storage_location=f"液氮罐-{random.randint(1, 3)}-{random.choice('ABC')}{random.randint(1, 9)}",
            )
            for _ in range(random.randint(1, 4))
        ]
        donors.append(donor)

    db.session.add_all(donors)
    db.session.commit()
    sample_total = db.session.scalar(select(func.count()).select_from(Sample))
    click.echo(f"已生成 {len(donors)} 位供体、{sample_total} 条样本记录")


@click.command("init-db")
@with_appcontext
def init_db() -> None:
    """直接按模型建表（不生成迁移脚本，仅用于快速验证）。"""
    db.create_all()
    click.echo("已按模型建表")
