"""项目配置：开发配置与生产配置分离，敏感信息优先从环境变量读取。"""

import os

from dotenv import load_dotenv

# 项目根目录（src 的上一级），.env 放在这里
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv(os.path.join(BASE_DIR, ".env"))

# 默认数据库：随项目一起提交的 SQLite 演示库（db/demo.sqlite3）。
# 课程实验环境在 .env 里把 DATABASE_URL 指向 PostgreSQL 即可切回实验库。
DEFAULT_SQLITE_PATH = os.path.join(BASE_DIR, "db", "demo.sqlite3")
DEFAULT_DATABASE_URI = "sqlite:///" + DEFAULT_SQLITE_PATH.replace("\\", "/")


class Config:
    """公共配置。"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or DEFAULT_DATABASE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # sqlite 不需要连接池预检
    SQLALCHEMY_ENGINE_OPTIONS = (
        {} if SQLALCHEMY_DATABASE_URI.startswith("sqlite") else {"pool_pre_ping": True}
    )

    # 分页：每页条数
    ITEMS_PER_PAGE = int(os.environ.get("ITEMS_PER_PAGE", "10"))


class DevelopmentConfig(Config):
    """开发配置：开启调试，方便看堆栈。"""

    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True


class ProductionConfig(Config):
    """生产配置：关闭调试，补齐 Cookie 安全属性。"""

    DEBUG = False
    TESTING = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # 若后续启用 HTTPS，再把下面这行打开
    # SESSION_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "http"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(name: str | None = None):
    """按名称取配置类，名称来自参数或环境变量 FLASK_CONFIG。"""
    key = (name or os.environ.get("FLASK_CONFIG") or "default").strip().lower()
    return config_map.get(key, DevelopmentConfig)
