from flask import Flask, session  # ✅ 加上這裡的 session
from .config import Config
from .extension import db, migrate, login, bootstrap, bcrypt,cache
# 載入 blueprint
from .routes.auth import auth
from .routes.home import home
from .routes.personal import personal
from flask_login import current_user

def create_app():
    app = Flask(__name__)
    # 初始化 login_manager
    login.init_app(app)
    login.login_view = "auth.login"  # 若未登入導向 login
    login.login_message = "請先登入系統"
    # 載入設定
    app.config.from_object(Config)
    cache.init_app(app)  # ✅ 這裡才正式啟用 Cache

    # 初始化擴展
    db.init_app(app)
    migrate.init_app(app, db)
    login.init_app(app)
    bootstrap.init_app(app)
    bcrypt.init_app(app)
    # 若有用 Flask-Session
    from flask_session import Session
    Session(app)  # ✅ 正確綁定應用

    # 全局 context processor
    # -----------------------------
    @app.context_processor
    def inject_user():
        if current_user.is_authenticated:
            return dict(current_user=current_user)
        return dict(current_user=None)
    # 註冊藍圖
    app.register_blueprint(auth)
    app.register_blueprint(home)
    app.register_blueprint(personal)
    return app