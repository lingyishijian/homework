"""供体管理蓝图：列表（含筛选与分页）、新增、编辑、删除、详情。"""

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import login_required
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..forms import DonorForm
from ..models import Donor, Sample
from ..utils import role_required

bp = Blueprint("donor", __name__, url_prefix="/donor")


def _page_arg() -> int:
    """读取 page 参数并做兜底：非法、负数、非数字都回退到 1。"""
    raw = request.args.get("page", "1")
    try:
        page = int(raw)
    except (TypeError, ValueError):
        return 1
    return page if page >= 1 else 1


@bp.route("/")
@login_required
def list_donors():
    """列表：支持按疾病类型筛选、按姓名/编号搜索，并分页（每页 10 条）。"""
    disease_type = (request.args.get("disease_type") or "").strip()
    keyword = (request.args.get("q") or "").strip()

    stmt = select(Donor)
    if disease_type:
        stmt = stmt.where(Donor.disease_type == disease_type)
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(db.or_(Donor.name.ilike(like), Donor.code.ilike(like)))

    # 数据质量筛选：缺年龄 / 还没有样本（首页的数据质量卡片会带这两个参数进来）
    missing = (request.args.get("missing") or "").strip()
    nosample = request.args.get("nosample") == "1"
    if missing == "age":
        stmt = stmt.where(Donor.age.is_(None))
    if nosample:
        stmt = stmt.where(~Donor.samples.any())

    stmt = stmt.order_by(Donor.id.desc())

    page = _page_arg()
    pagination = db.paginate(
        stmt,
        page=page,
        per_page=current_app.config["ITEMS_PER_PAGE"],
        error_out=False,
    )
    if page > pagination.pages and pagination.pages > 0:
        # 页码超出总页数时退回最后一页
        return redirect(
            url_for(
                "donor.list_donors",
                page=pagination.pages,
                disease_type=disease_type,
                q=keyword,
            )
        )

    disease_types = db.session.scalars(
        select(Donor.disease_type).group_by(Donor.disease_type).order_by(Donor.disease_type)
    ).all()

    return render_template(
        "donor/list.html",
        pagination=pagination,
        donors=pagination.items,
        disease_types=disease_types,
        disease_type=disease_type,
        keyword=keyword,
        missing=missing,
        nosample=nosample,
    )


@bp.route("/<int:donor_id>")
@login_required
def detail(donor_id: int):
    donor = db.get_or_404(Donor, donor_id)
    sample_count = db.session.scalar(
        select(func.count()).select_from(Sample).where(Sample.donor_id == donor_id)
    )
    return render_template("donor/detail.html", donor=donor, sample_count=sample_count)


@bp.route("/add", methods=["GET", "POST"])
@role_required("admin", "technician")
def add_donor():
    form = DonorForm()
    if form.validate_on_submit():
        donor = Donor(
            code=form.code.data.strip(),
            name=form.name.data.strip(),
            gender=form.gender.data,
            age=form.age.data,
            disease_type=form.disease_type.data.strip(),
        )
        db.session.add(donor)
        try:
            db.session.commit()
        except IntegrityError:
            # 唯一约束冲突：回滚后给出友好提示，不让框架默认错误页暴露给用户
            db.session.rollback()
            form.code.errors.append("该供体编号已存在，请更换后重试")
            flash("保存失败：供体编号重复", "danger")
            return render_template("donor/form.html", form=form, mode="add"), 200
        flash(f"供体 {donor.code} 添加成功", "success")
        return redirect(url_for("donor.list_donors"))
    return render_template("donor/form.html", form=form, mode="add")


@bp.route("/<int:donor_id>/edit", methods=["GET", "POST"])
@role_required("admin", "technician")
def edit_donor(donor_id: int):
    donor = db.get_or_404(Donor, donor_id)
    form = DonorForm(obj=donor)
    if form.validate_on_submit():
        donor.code = form.code.data.strip()
        donor.name = form.name.data.strip()
        donor.gender = form.gender.data
        donor.age = form.age.data
        donor.disease_type = form.disease_type.data.strip()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.code.errors.append("该供体编号已被其他记录占用")
            flash("保存失败：供体编号重复", "danger")
            return render_template("donor/form.html", form=form, mode="edit", donor=donor), 200
        flash(f"供体 {donor.code} 已更新", "success")
        return redirect(url_for("donor.detail", donor_id=donor.id))
    return render_template("donor/form.html", form=form, mode="edit", donor=donor)


@bp.route("/<int:donor_id>/delete", methods=["POST"])
@role_required("admin")
def delete_donor(donor_id: int):
    donor = db.get_or_404(Donor, donor_id)
    code = donor.code
    # 级联删除该供体下的样本（模型里配置了 cascade）
    db.session.delete(donor)
    db.session.commit()
    flash(f"供体 {code} 已删除", "success")
    return redirect(url_for("donor.list_donors"))
