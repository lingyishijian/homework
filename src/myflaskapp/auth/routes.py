"""认证与用户管理蓝图：登录、登出、用户列表、改角色、重置密码。"""

from urllib.parse import urlparse

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import select

from ..extensions import db
from ..forms import LoginForm, ResetPasswordForm, RoleForm
from ..models import ROLE_LABELS, User
from ..utils import admin_required

bp = Blueprint("auth", __name__)


def _safe_next(target: str | None) -> str:
    """只允许站内相对地址，避免开放重定向。"""
    if not target:
        return url_for("main.index")
    parsed = urlparse(target)
    if parsed.netloc or parsed.scheme or not target.startswith("/"):
        return url_for("main.index")
    return target


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(select(User).where(User.username == form.username.data.strip()))
        # 统一提示，不区分“用户名不存在”和“密码错误”，避免泄露账号信息
        if user is None or not user.check_password(form.password.data):
            flash("用户名或密码错误", "danger")
            return render_template("auth/login.html", form=form), 200
        login_user(user, remember=form.remember.data)
        flash(f"欢迎回来，{user.username}", "success")
        return redirect(_safe_next(request.args.get("next")))

    return render_template("auth/login.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("已退出登录", "info")
    return redirect(url_for("auth.login"))


@bp.route("/users")
@admin_required
def users():
    rows = db.session.scalars(select(User).order_by(User.id)).all()
    role_form = RoleForm()
    reset_form = ResetPasswordForm()
    return render_template(
        "auth/users.html",
        users=rows,
        role_form=role_form,
        reset_form=reset_form,
        role_labels=ROLE_LABELS,
    )


@bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def change_role(user_id: int):
    user = db.get_or_404(User, user_id)
    form = RoleForm()
    if not form.validate_on_submit():
        flash("角色参数不合法", "danger")
        return redirect(url_for("auth.users"))
    if user.id == current_user.id:
        # 防止管理员把自己降级后无人可管理
        flash("不能修改当前登录账号自己的角色", "warning")
        return redirect(url_for("auth.users"))
    user.role = form.role.data
    db.session.commit()
    flash(f"已将用户 {user.username} 的角色调整为“{user.role_label}”", "success")
    return redirect(url_for("auth.users"))


@bp.route("/users/<int:user_id>/reset-password", methods=["POST"])
@admin_required
def reset_password(user_id: int):
    user = db.get_or_404(User, user_id)
    form = ResetPasswordForm()
    if not form.validate_on_submit():
        flash("新密码不合法：至少 6 位", "danger")
        return redirect(url_for("auth.users"))
    user.set_password(form.password.data)
    db.session.commit()
    flash(f"已重置用户 {user.username} 的密码，该用户下次登录请使用新密码", "success")
    return redirect(url_for("auth.users"))


@bp.route("/profile")
@login_required
def profile():
    if not current_user.is_authenticated:  # pragma: no cover - 由装饰器保证
        abort(401)
    return render_template("auth/profile.html")
