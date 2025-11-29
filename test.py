from app import create_app
from app.extension import db
from app.models.auth import Delivery,HeadPicture,Category,Tag,Book,Statue


# 建立 Flask app context
app = create_app()
with app.app_context():
    # url = r'D:\專案製作\second_book_system\app\static\head_picture\images.jpg'  # 使用 raw string

    # head = HeadPicture(picture=url)
    # db.session.add(head)
    # db.session.commit()
    # print("✅ 新增成功！")
    data = ['待出售','交易中','已售出']
    for name in data:
    # 建立 Category
        procee = Statue(statue=name)
        db.session.add(procee)
        db.session.flush()  # 取得 category.id
    
    
    db.session.commit()
    print("✅ 已成功存入資料庫")