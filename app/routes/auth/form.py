from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SubmitField,
    PasswordField,
    BooleanField,
    TextAreaField,
    SelectField,
)
from wtforms.validators import DataRequired, Length, EqualTo, Email, ValidationError, Optional
from app.models.auth import User
from email_validator import validate_email, EmailNotValidError


# 第一步註冊：帳號、信箱、密碼
class RegisterFirst(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField(
        "Password", validators=[DataRequired(), Length(min=8, max=20, message="密碼介於8~20字")]
    )
    confirm = PasswordField(
        "Repeat Password", validators=[DataRequired(), EqualTo("password", message="必須與 password 相同")]
    )
    submit = SubmitField("下一步")

    # 驗證使用者名稱
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError("Username 已被使用")

    # 驗證信箱
    def validate_email(self, email):
        email = User.query.filter_by(email=email.data).first()
        if email:
            raise ValidationError("Email 已被註冊")


# 第二步註冊：個人資料
class RegisterSecond(FlaskForm):
    gender = SelectField(
        "Gender",
        choices=[("男性", "男性"), ("女性", "女性"), ("其他", "其他")],
        validators=[Optional()],
    )
    phone = StringField(
        "Phone",
        validators=[Optional(), Length(min=8, max=20, message="電話號碼長度不符")],
    )
    personal_desc = TextAreaField(
        "Personal Description",
        validators=[Optional(), Length(max=300, message="自我介紹請勿超過300字")],
    )
    delivery = SelectField(
        "Preferred Delivery Method",
        choices=[("1", "宅配"), ("2", "面交"), ("3", "不指定")],
        validators=[Optional()],
    )
    head = SelectField("Head Picture", choices=[], validators=[Optional()])
    submit = SubmitField("完成")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=20)])
    submit = SubmitField("登入")

class ForgotPasswordForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[DataRequired(message="請輸入 Email"), Email(message="請輸入正確的 Email 格式")]
    )
    submit = SubmitField("重設密碼")

    # 驗證信箱是否存在
    def validate_email(self, field):
        user = User.query.filter_by(email=field.data).first()
        if not user:
            raise ValidationError("此 Email 尚未註冊，無法重設密碼")
        

class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "新密碼",
        validators=[
            DataRequired(message="請輸入密碼"),
            Length(min=8, max=20, message="密碼長度需介於8~20字")
        ]
    )
    confirm = PasswordField(
        "確認新密碼",
        validators=[
            DataRequired(message="請再次輸入密碼"),
            EqualTo('password', message="兩次密碼必須相同")
        ]
    )
    submit = SubmitField("重設密碼")