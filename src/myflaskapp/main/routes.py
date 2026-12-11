"""首页蓝图：数据概览 + 数据看板。"""

from collections import Counter, defaultdict
from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func, select

from ..extensions import db
from ..models import Donor, Sample, User

bp = Blueprint("main", __name__)

AGE_BUCKETS = [
    ("<30", 0, 29),
    ("30-39", 30, 39),
    ("40-49", 40, 49),
    ("50-59", 50, 59),
    ("60+", 60, 200),
]


@bp.route("/")
def index():
    """概览页：记录总数、疾病分布、数据质量提示、最近录入。"""
    donor_count = db.session.scalar(select(func.count()).select_from(Donor)) or 0
    sample_count = db.session.scalar(select(func.count()).select_from(Sample)) or 0
    user_count = db.session.scalar(select(func.count()).select_from(User)) or 0

    top_disease = db.session.execute(
        select(Donor.disease_type, func.count(Donor.id).label("cnt"))
        .group_by(Donor.disease_type)
        .order_by(func.count(Donor.id).desc(), Donor.disease_type)
        .limit(5)
    ).all()

    latest_donors = db.session.scalars(select(Donor).order_by(Donor.id.desc()).limit(5)).all()

    # 数据质量：缺年龄、还没有样本的供体（可点击直接筛选）
    missing_age = db.session.scalar(
        select(func.count()).select_from(Donor).where(Donor.age.is_(None))
    ) or 0
    no_sample = db.session.scalar(
        select(func.count()).select_from(Donor).where(~Donor.samples.any())
    ) or 0
    avg_age = db.session.scalar(select(func.avg(Donor.age))) or 0

    return render_template(
        "main/index.html",
        donor_count=donor_count,
        sample_count=sample_count,
        user_count=user_count,
        top_disease=top_disease,
        latest_donors=latest_donors,
        missing_age=missing_age,
        no_sample=no_sample,
        avg_age=round(float(avg_age), 1),
        samples_per_donor=round(sample_count / donor_count, 1) if donor_count else 0,
        today=date.today(),
    )


@bp.route("/stats")
@login_required
def stats():
    """数据看板：四张图 + 关键指标。"""
    donor_count = db.session.scalar(select(func.count()).select_from(Donor)) or 0
    sample_count = db.session.scalar(select(func.count()).select_from(Sample)) or 0

    # 1) 疾病类型的样本数（柱状图）
    disease_rows = db.session.execute(
        select(Donor.disease_type, func.count(Sample.id).label("cnt"))
        .join(Sample, Sample.donor_id == Donor.id)
        .group_by(Donor.disease_type)
        .order_by(func.count(Sample.id).desc())
    ).all()

    # 2) 样本类型占比（环形图）
    type_rows = db.session.execute(
        select(Sample.sample_type, func.count(Sample.id)).group_by(Sample.sample_type).order_by(
            func.count(Sample.id).desc()
        )
    ).all()

    # 3) 供体年龄分布（柱状图）
    ages = db.session.scalars(select(Donor.age)).all()
    known_ages = [a for a in ages if a is not None]
    age_labels, age_values = [], []
    for label, low, high in AGE_BUCKETS:
        age_labels.append(label)
        age_values.append(sum(1 for a in known_ages if low <= a <= high))
    if len(known_ages) < len(ages):
        age_labels.append("未知")
        age_values.append(len(ages) - len(known_ages))

    # 4) 样本采集月份趋势（折线图）：在 Python 侧按月归并，避免依赖数据库方言函数
    collected = db.session.scalars(select(Sample.collected_on)).all()
    month_counter = Counter(d.strftime("%Y-%m") for d in collected if d)
    months = sorted(month_counter)

    # 关键指标
    avg_age = round(sum(known_ages) / len(known_ages), 1) if known_ages else 0
    complete_rate = round(len(known_ages) / len(ages) * 100, 1) if ages else 0
    donors_with_samples = db.session.scalar(
        select(func.count(func.distinct(Sample.donor_id)))
    ) or 0

    return render_template(
        "main/stats.html",
        donor_count=donor_count,
        sample_count=sample_count,
        disease_labels=[r.disease_type for r in disease_rows],
        disease_values=[r.cnt for r in disease_rows],
        type_labels=[r[0] for r in type_rows],
        type_values=[r[1] for r in type_rows],
        age_labels=age_labels,
        age_values=age_values,
        month_labels=months,
        month_values=[month_counter[m] for m in months],
        avg_age=avg_age,
        complete_rate=complete_rate,
        donors_with_samples=donors_with_samples,
        samples_per_donor=round(sample_count / donor_count, 1) if donor_count else 0,
    )


@bp.app_template_filter("disease_badge")
def disease_badge(value: str) -> str:
    """给疾病类型一个稳定的颜色类名，纯展示用。"""
    if not value:
        return "badge-gray"
    colors = ["badge-blue", "badge-green", "badge-orange", "badge-purple", "badge-red"]
    return colors[sum(ord(c) for c in value) % len(colors)]
