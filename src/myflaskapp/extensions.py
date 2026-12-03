"""扩展对象统一放在这里，只创建、不绑定应用，绑定在应用工厂中完成。

这样做的目的：模型、蓝图、CLI 命令都可以 `from .extensions import db`，
而不会回头 import 应用工厂，从根上避免循环导入。
"""

from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()

login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "请先登录"
login_manager.login_message_category = "warning"
