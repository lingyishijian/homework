"""通用工具：登录校验 + 角色校验装饰器。"""

from functools import wraps

from flask import abort
from flask_login import current_user

from .extensions import login_manager


def role_required(*roles):
    """限制只允许指定角色访问。

    先判断登录：未登录时走 Flask-Login 的未授权流程（跳转登录页，带 next 参数）；
    已登录但角色不符返回 403。
    """

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


admin_required = role_required("admin")
