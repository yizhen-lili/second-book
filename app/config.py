class Config:
    SECRET_KEY = "your_secret_key"
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:12345678@127.0.0.1:3306/second_book"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # === 新增以下 Session 設定 ===
    SESSION_TYPE = "filesystem"       # 使用檔案系統存 session（最簡單）
    SESSION_PERMANENT = False         # 不讓 session 永久化（可選）
    SESSION_USE_SIGNER = True         # 讓 cookie 內容被簽章（安全性提升）