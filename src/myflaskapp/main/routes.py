"""首页蓝图：数据概览。"""

from flask import Blueprint, render_template
from sqlalchemy import func, select

from ..extensions import db
from ..models import Donor, Sample, User

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    """概览页：各实体记录总数 + 疾病类型分布前 5 名。"""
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

    return render_template(
        "main/index.html",
        donor_count=donor_count,
        sample_count=sample_count,
        user_count=user_count,
        top_disease=top_disease,
        latest_donors=latest_donors,
    )


@bp.app_template_filter("disease_badge")
def disease_badge(value: str) -> str:
    """给疾病类型一个稳定的颜色类名，纯展示用。"""
    if not value:
        return "badge-gray"
    colors = ["badge-blue", "badge-green", "badge-orange", "badge-purple", "badge-red"]
    return colors[sum(ord(c) for c in value) % len(colors)]
