"""应用工厂：加载配置 → 初始化扩展 → 注册蓝图/错误页/CLI 命令。"""

from flask import Flask, render_template

from .config import get_config
from .extensions import csrf, db, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    # 1. 扩展初始化（扩展对象在 extensions.py 中创建，这里只绑定）
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.init_app(app)

    # 2. 导入模型：保证 flask db migrate 能发现所有表
    from . import models  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(models.User, int(user_id))

    # 3. 注册蓝图
    from .auth import bp as auth_bp
    from .donor import bp as donor_bp
    from .main import bp as main_bp
    from .queries import bp as queries_bp
    from .sample import bp as sample_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(sample_bp)
    app.register_blueprint(queries_bp)

    register_error_handlers(app)
    register_filters(app)
    register_commands(app)

    return app


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(401)
    def unauthorized(error):
        return render_template("errors/401.html"), 401

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500


def register_filters(app: Flask) -> None:
    @app.template_filter("cn_date")
    def cn_date(value):
        if not value:
            return ""
        return value.strftime("%Y-%m-%d")


def register_commands(app: Flask) -> None:
    from .cli import register_cli

    register_cli(app)


def main() -> None:
    """`uv run myflaskapp` 或安装后的命令入口：以开发模式启动。"""
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=app.config.get("DEBUG", False))
