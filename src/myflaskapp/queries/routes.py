"""查询统计蓝图：五个 ORM 查询页面 + 图表 + CSV 导出。

全部使用 SQLAlchemy 2.0 的 select() 构造，不使用 text() 原生 SQL。
"""

import csv
import io
from urllib.parse import quote

from flask import Blueprint, Response, render_template, request
from flask_login import login_required
from sqlalchemy import func, select

from ..extensions import db
from ..models import Donor, Sample

bp = Blueprint("queries", __name__, url_prefix="/queries")

CSV_MIME = "text/csv; charset=utf-8"


def _q1_stmt(disease_type: str, gender: str):
    """查询一：单表条件查询。"""
    stmt = select(Donor)
    if disease_type:
        stmt = stmt.where(Donor.disease_type == disease_type)
    if gender:
        stmt = stmt.where(Donor.gender == gender)
    return stmt.order_by(Donor.code)


def _q2_stmt(sample_type: str, join_type: str):
    """查询二：多表连接查询（样本 ⋈ 供体）。"""
    if join_type == "outer":
        # 外连接：保留没有样本的供体（此时样本字段为 None）
        stmt = (
            select(
                Donor.code,
                Donor.name,
                Donor.disease_type,
                Sample.sample_type,
                Sample.volume_ml,
                Sample.collected_on,
            )
            .join(Sample, Sample.donor_id == Donor.id, isouter=True)
            .order_by(Donor.code, Sample.id)
        )
    else:
        stmt = (
            select(
                Donor.code,
                Donor.name,
                Donor.disease_type,
                Sample.sample_type,
                Sample.volume_ml,
                Sample.collected_on,
            )
            .join(Donor, Sample.donor_id == Donor.id)
            .order_by(Donor.code, Sample.id)
        )
    if sample_type:
        stmt = stmt.where(Sample.sample_type == sample_type)
    return stmt


def _q3_stmt():
    """查询三：分组统计，每种疾病类型的样本数量。"""
    return (
        select(
            Donor.disease_type,
            func.count(Sample.id).label("sample_count"),
            func.count(func.distinct(Donor.id)).label("donor_count"),
        )
        .join(Sample, Sample.donor_id == Donor.id)
        .group_by(Donor.disease_type)
        .order_by(func.count(Sample.id).desc())
    )


def _q4_stmt(min_count: int):
    """查询四：带 HAVING 的分组查询。"""
    return (
        select(Donor.disease_type, func.count(Sample.id).label("sample_count"))
        .join(Sample, Sample.donor_id == Donor.id)
        .group_by(Donor.disease_type)
        .having(func.count(Sample.id) >= min_count)
        .order_by(func.count(Sample.id).desc())
    )


def _q5_stmt(code: str):
    """查询五：嵌套查询（子查询 + IN）。"""
    target = db.session.scalar(select(Donor).where(Donor.code == code))
    if target is None:
        return None, None
    sub = select(Donor.id).where(Donor.disease_type == target.disease_type)
    stmt = select(Donor).where(Donor.id.in_(sub), Donor.id != target.id).order_by(Donor.code)
    return target, stmt


# ---------------------------------------------------------------- 查询页
@bp.route("/q1")
@login_required
def q1():
    disease_type = (request.args.get("disease_type") or "").strip()
    gender = (request.args.get("gender") or "").strip()
    rows = db.session.scalars(_q1_stmt(disease_type, gender)).all()
    disease_types = db.session.scalars(
        select(Donor.disease_type).group_by(Donor.disease_type).order_by(Donor.disease_type)
    ).all()
    return render_template(
        "queries/q1.html",
        rows=rows,
        disease_types=disease_types,
        disease_type=disease_type,
        gender=gender,
    )


@bp.route("/q2")
@login_required
def q2():
    sample_type = (request.args.get("sample_type") or "").strip()
    join_type = request.args.get("join_type") or "inner"
    rows = db.session.execute(_q2_stmt(sample_type, join_type)).all()
    sample_types = db.session.scalars(
        select(Sample.sample_type).group_by(Sample.sample_type).order_by(Sample.sample_type)
    ).all()
    return render_template(
        "queries/q2.html",
        rows=rows,
        sample_types=sample_types,
        sample_type=sample_type,
        join_type=join_type,
    )


@bp.route("/q3")
@login_required
def q3():
    rows = db.session.execute(_q3_stmt()).all()
    return render_template("queries/q3.html", rows=rows)


@bp.route("/q4")
@login_required
def q4():
    min_count = request.args.get("min_count", type=int)
    if min_count is None or min_count < 0:
        min_count = 2
    rows = db.session.execute(_q4_stmt(min_count)).all()
    return render_template("queries/q4.html", rows=rows, min_count=min_count)


@bp.route("/q5")
@login_required
def q5():
    code = (request.args.get("code") or "").strip()
    target, stmt = (None, None)
    rows = []
    if code:
        target, stmt = _q5_stmt(code)
        if stmt is not None:
            rows = db.session.scalars(stmt).all()
    codes = db.session.scalars(select(Donor.code).order_by(Donor.code)).all()
    return render_template(
        "queries/q5.html",
        rows=rows,
        target=target,
        code=code,
        codes=codes,
    )


@bp.route("/chart")
@login_required
def chart():
    rows = db.session.execute(_q3_stmt()).all()
    labels = [r.disease_type for r in rows]
    values = [r.sample_count for r in rows]
    return render_template("queries/chart.html", labels=labels, values=values)


# ---------------------------------------------------------------- CSV 导出
def _csv_response(filename: str, header: list[str], data_rows: list[list]) -> Response:
    """统一的 CSV 响应：utf-8-sig 便于 Excel 识别中文，文件名按 RFC 8187 编码。"""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(header)
    writer.writerows(data_rows)
    payload = "\ufeff" + buffer.getvalue()  # BOM，Excel 打开不乱码

    disposition = f"attachment; filename=export.csv; filename*=UTF-8''{quote(filename)}"
    return Response(
        payload,
        mimetype=CSV_MIME,
        headers={"Content-Disposition": disposition},
    )


@bp.route("/q1/export")
@login_required
def q1_export():
    disease_type = (request.args.get("disease_type") or "").strip()
    gender = (request.args.get("gender") or "").strip()
    rows = db.session.scalars(_q1_stmt(disease_type, gender)).all()
    data = [[d.code, d.name, d.gender, d.age, d.disease_type] for d in rows]
    return _csv_response("供体查询结果.csv", ["供体编号", "姓名", "性别", "年龄", "疾病类型"], data)


@bp.route("/q2/export")
@login_required
def q2_export():
    sample_type = (request.args.get("sample_type") or "").strip()
    join_type = request.args.get("join_type") or "inner"
    rows = db.session.execute(_q2_stmt(sample_type, join_type)).all()
    data = [
        [
            r.code,
            r.name,
            r.disease_type,
            r.sample_type or "",
            float(r.volume_ml) if r.volume_ml is not None else "",
            r.collected_on.strftime("%Y-%m-%d") if r.collected_on else "",
        ]
        for r in rows
    ]
    return _csv_response(
        "样本供体联合查询.csv",
        ["供体编号", "姓名", "疾病类型", "样本类型", "体积(mL)", "采集日期"],
        data,
    )


@bp.route("/q3/export")
@login_required
def q3_export():
    rows = db.session.execute(_q3_stmt()).all()
    data = [[r.disease_type, r.sample_count, r.donor_count] for r in rows]
    return _csv_response("疾病类型样本统计.csv", ["疾病类型", "样本数", "供体数"], data)
