from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    SubmitField,
    PasswordField,
    BooleanField,
    TextAreaField,
    SelectField,
    SelectMultipleField,
    IntegerField,
    FileField)
from flask_wtf.file import FileField, FileRequired
from wtforms.validators import DataRequired, Length, EqualTo, Email, ValidationError, Optional, NumberRange
from app.models.auth import Book


class CreateBookForm(FlaskForm):
    picture = FileField(
        "圖片上傳",
        validators=[FileRequired(message="只能是.jpg .jpeg .png .gif")])
    name = StringField("書名", validators=[DataRequired(message="請輸入書名")])
    auth = StringField("作者", validators=[DataRequired(message="請輸入作者名稱")])
    price = IntegerField(
        "價格",
        validators=[
            DataRequired(message="請輸入價格"),
            NumberRange(min=0, message="價格必須大於或等於0")
        ])
    descript = TextAreaField("描述")

    statue = SelectField(
        "狀態",
        choices=[("1", "待出售"), ("2", "交易中"), ("3", "已售出")],
        validators=[DataRequired()]
    )

    tag = SelectMultipleField("標籤", choices=[], coerce=int)
    submit = SubmitField("新增書籍")

class ReviseBookForm(FlaskForm):
    picture = FileField("圖片上傳")  # 不再 FileRequired
    name = StringField("書名")
    auth = StringField("作者")
    price = StringField("價格")
    descript = TextAreaField("描述")
    statue = SelectField(
        "狀態",
        choices=[("1", "待出售"), ("2", "交易中"), ("3", "已售出")]
    )
    tag = SelectMultipleField("標籤", choices=[], coerce=int)
    submit = SubmitField("儲存修改")   


class ReviewForm(FlaskForm):
    star = SelectField(
        "星等評分",
        choices=[(str(i), f"{i} ⭐") for i in range(1, 6)],
        validators=[DataRequired(message="請選擇星等")],
        coerce=str
    )
    review = TextAreaField(
        "評論內容",
        validators=[
            DataRequired(message="請輸入評論內容"),
            Length(min=5, max=500, message="評論內容需介於 5 到 500 字之間")
        ]
    )
    submit = SubmitField("上傳")

