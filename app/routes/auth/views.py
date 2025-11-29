from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, current_user, login_required
from app.extension import db,login
from app.models.auth import User,HeadPicture
from app.routes.auth.form import RegisterFirst, RegisterSecond,LoginForm,ForgotPasswordForm,ResetPasswordForm
import uuid
from app.routes.auth import auth

# ✅ 關鍵：這個函式是 Flask-Login 用來重新載入使用者的
@login.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
# --------------------------
# 🏠 首頁
# --------------------------
@auth.route("/")
def index():
    picture = url_for('static', filename='images/upload.jpg') 
    # 如果使用者已登入，直接導向 home
    if current_user.is_authenticated:
        head_url=current_user.head_picture.picture.split("app\\static\\")[-1].replace("\\", "/")
        session['user']={'head':head_url}
        login_user(current_user)
        return redirect(url_for("home.index"))
    return render_template("index.html", picture=picture, form_type="home")

# --------------------------
# 🔐 登入
# --------------------------
@auth.route("/login", methods=['GET', 'POST'])
def login():
    form = LoginForm()
    picture = url_for('static', filename='images/upload.jpg') 
    # 如果使用者已登入，直接導向 home
    if current_user.is_authenticated:
        return redirect(url_for("home.index"))
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            head_url=user.head_picture.picture.split("app\\static\\")[-1].replace("\\", "/")
            session['user']={'head':head_url}
            print(head_url)
            return redirect(url_for("home.index"))
        else:
            flash("❌ 帳號或密碼錯誤", "danger")
            return redirect(url_for("auth.login"))

    return render_template("index.html", form=form, picture=picture, form_type="login")

# --------------------------
# 🚪 登出
# --------------------------
@auth.route("/logout")
@login_required
def logout():
    session.pop('_flashes', None)  # 清掉舊的 flash
    logout_user()
    flash("👋 已登出", "info")
    return redirect(url_for("auth.index"))

# --------------------------
# 🧾 註冊第一步
# --------------------------
@auth.route("/register1", methods=['GET', 'POST'])
def register1():
    form = RegisterFirst()
    picture = url_for('static', filename='images/upload.jpg')

    if form.validate_on_submit():
        username = form.username.data
        email = form.email.data
        password = generate_password_hash(form.password.data)

        account = f'c{uuid.uuid4().hex[:8]}'
        user = User(username=username, email=email, password=password, account=account)
        db.session.add(user)
        db.session.commit()

        session['temp_user_id'] = user.id
        return redirect(url_for('auth.register2'))
        # 如果表單有錯誤，將錯誤訊息用 flash 顯示
    if form.errors:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"❌ {getattr(form, field).label.text}：{error}", "danger")


    return render_template("index.html", form=form, picture=picture, form_type="register1")

# --------------------------
# 🧾 註冊第二步
# --------------------------
@auth.route("/register2", methods=['GET', 'POST'])
def register2():
    form = RegisterSecond()
    picture = url_for('static', filename='images/upload.jpg') 
    user_id = session.get('temp_user_id')

    if not user_id:
        flash("⚠️ 註冊步驟錯誤，請重新開始", "warning")
        return redirect(url_for('auth.register1'))

    user = User.query.get(user_id)

    if not user:
        flash("⚠️ 找不到該使用者", "warning")
        return redirect(url_for('auth.register1'))
    
    head_pictures = HeadPicture.query.all()
    form.head.choices = [(str(h.id), h.picture.split("app\\static\\")[-1].replace("\\", "/")) for h in head_pictures]
 
    if form.validate_on_submit():
        user.gender = form.gender.data if form.gender.data else None
        user.phone = form.phone.data if form.phone.data else None
        user.personal_desc = form.personal_desc.data if form.personal_desc.data else None
        user.head_id = int(form.head.data) if form.head.data else None
        user.delivery_id = int(form.delivery.data) if form.delivery.data else None
        db.session.commit()
        session.pop('temp_user_id', None)
        flash("✅ 註冊完成！請登入", "success")
        return redirect(url_for('auth.login'))

    return render_template("index.html", picture=picture,form=form , form_type="register2")


# 忘記密碼1
@auth.route("/forgot-password", methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()  # 你需要建立這個表單
    if form.validate_on_submit():
        email = form.email.data
        user = User.query.filter_by(email=email).first()
        session['temp_user_id'] = user.id
        return redirect(url_for('auth.reset_password'))

    picture = url_for('static', filename='images/upload.jpg')
    return render_template("index.html", picture=picture, form=form, form_type="forgot_password")

@auth.route("/reset-password", methods=['GET', 'POST'])
def reset_password():
    form = ResetPasswordForm()  # 你需要建立這個表單
    picture = url_for('static', filename='images/upload.jpg') 
    user_id=session.get('temp_user_id')
    user=User.query.get(user_id)#會直接先看session沒有才會去資料果適用filter_by每次都會查找資料見效率會變慢
    if form.validate_on_submit():
        # 更新密碼
        user.password = generate_password_hash(form.password.data)
        db.session.commit()
        flash("✅ 密碼已成功重設，請使用新密碼登入", "success")
        return redirect(url_for('auth.login'))

    return render_template("index.html", form=form, form_type="reset_password",picture=picture)

