"""样本管理蓝图：为供体添加子记录、删除样本。"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import select

from ..extensions import db
from ..forms import SampleForm
from ..models import Donor, Sample
from ..utils import role_required

bp = Blueprint("sample", __name__, url_prefix="/sample")


def _donor_choices() -> list[tuple[int, str]]:
    """从数据库动态加载下拉框选项。"""
    donors = db.session.scalars(select(Donor).order_by(Donor.code)).all()
    return [(d.id, f"{d.code} - {d.name}（{d.disease_type}）") for d in donors]


@bp.route("/add", methods=["GET", "POST"])
@role_required("admin", "technician")
def add_sample():
    form = SampleForm()
    form.donor_id.choices = _donor_choices()

    if request.method == "GET":
        preset = request.args.get("donor_id", type=int)
        if preset:
            form.donor_id.data = preset

    if form.validate_on_submit():
        sample = Sample(
            donor_id=form.donor_id.data,
            sample_type=form.sample_type.data.strip(),
            volume_ml=form.volume_ml.data,
            collected_on=form.collected_on.data,
            storage_location=(form.storage_location.data or "").strip() or None,
        )
        db.session.add(sample)
        db.session.commit()
        flash(f"已为供体添加样本：{sample.sample_type}", "success")
        return redirect(url_for("donor.detail", donor_id=sample.donor_id))

    return render_template("sample/form.html", form=form)


@bp.route("/<int:sample_id>/delete", methods=["POST"])
@role_required("admin")
def delete_sample(sample_id: int):
    sample = db.get_or_404(Sample, sample_id)
    donor_id = sample.donor_id
    db.session.delete(sample)
    db.session.commit()
    flash("样本已删除", "success")
    return redirect(url_for("donor.detail", donor_id=donor_id))
