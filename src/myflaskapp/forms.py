"""表单定义：字段校验都在服务端完成。"""

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    DecimalField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from .models import ROLE_CHOICES

GENDER_CHOICES = [("男", "男"), ("女", "女"), ("未知", "未知")]


class DonorForm(FlaskForm):
    code = StringField(
        "供体编号",
        validators=[DataRequired(message="供体编号不能为空"), Length(max=20, message="不超过 20 个字符")],
    )
    name = StringField(
        "姓名",
        validators=[DataRequired(message="姓名不能为空"), Length(max=50, message="不超过 50 个字符")],
    )
    gender = SelectField("性别", choices=GENDER_CHOICES, default="未知")
    age = IntegerField(
        "年龄",
        validators=[Optional(), NumberRange(min=0, max=120, message="年龄需在 0~120 之间")],
    )
    disease_type = StringField(
        "疾病类型",
        validators=[DataRequired(message="疾病类型不能为空"), Length(max=50)],
    )
    submit = SubmitField("保存")


class SampleForm(FlaskForm):
    donor_id = SelectField("所属供体", coerce=int, validators=[DataRequired(message="请选择供体")])
    sample_type = StringField(
        "样本类型",
        validators=[DataRequired(message="样本类型不能为空"), Length(max=30)],
    )
    volume_ml = DecimalField(
        "体积(mL)",
        validators=[Optional(), NumberRange(min=0, max=10000, message="体积需在 0~10000 之间")],
        places=2,
    )
    collected_on = DateField("采集日期", validators=[Optional()])
    storage_location = StringField("存放位置", validators=[Optional(), Length(max=50)])
    submit = SubmitField("保存")


class LoginForm(FlaskForm):
    username = StringField("用户名", validators=[DataRequired(message="请输入用户名")])
    password = PasswordField("密码", validators=[DataRequired(message="请输入密码")])
    remember = BooleanField("记住我")
    submit = SubmitField("登录")


class RoleForm(FlaskForm):
    role = SelectField("角色", choices=ROLE_CHOICES, validators=[DataRequired()])
    submit = SubmitField("修改角色")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "新密码",
        validators=[DataRequired(message="请输入新密码"), Length(min=6, message="密码至少 6 位")],
    )
    submit = SubmitField("重置密码")
