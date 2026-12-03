"""数据模型：供体、样本、系统用户。"""

from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

ROLE_CHOICES = [
    ("admin", "管理员"),
    ("technician", "录入员"),
    ("viewer", "访客"),
]
ROLE_LABELS = dict(ROLE_CHOICES)


class Donor(db.Model):
    """供体：主实体，字段 5 个（不含主键）。"""

    __tablename__ = "donor"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False, unique=True, comment="供体编号")
    name = db.Column(db.String(50), nullable=False, comment="姓名")
    gender = db.Column(db.String(4), nullable=False, default="未知")
    age = db.Column(db.Integer)
    disease_type = db.Column(db.String(50), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    samples = db.relationship(
        "Sample",
        back_populates="donor",
        cascade="all, delete-orphan",
        order_by="Sample.id",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Donor {self.code} {self.name}>"


class Sample(db.Model):
    """样本：属于某个供体，用于演示外键与多表查询。"""

    __tablename__ = "sample"

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(
        db.Integer, db.ForeignKey("donor.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sample_type = db.Column(db.String(30), nullable=False, comment="样本类型，如血清/血浆/组织")
    volume_ml = db.Column(db.Numeric(8, 2))
    collected_on = db.Column(db.Date, default=date.today)
    storage_location = db.Column(db.String(50))

    donor = db.relationship("Donor", back_populates="samples")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Sample {self.id} {self.sample_type}>"


class User(UserMixin, db.Model):
    """系统用户：密码只存哈希，角色决定权限边界。"""

    __tablename__ = "app_user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="viewer")
    created_at = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)

    @property
    def role_label(self) -> str:
        return ROLE_LABELS.get(self.role, self.role)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def can_edit(self) -> bool:
        """管理员与录入员可以新增、编辑。"""
        return self.role in ("admin", "technician")

    @property
    def can_delete(self) -> bool:
        """只有管理员可以删除。"""
        return self.role == "admin"

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User {self.username} {self.role}>"
