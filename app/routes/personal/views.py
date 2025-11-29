from . import personal
from flask import Blueprint, render_template, redirect, url_for, session, request, flash,current_app
from flask_login import  current_user
from app.models.auth import Book,Tag,BookTag,BookRecord,BookReview,Favorite
from app.servise.method import get_categories
from app.routes.personal.form import CreateBookForm,ReviseBookForm
from app.extension import db
import os
from werkzeug.utils import secure_filename



@personal.app_context_processor
def inject_categories():
    return dict(categories=get_categories())

@personal.context_processor
def inject_user_head():
    head = session.get('user', {}).get('head', None)
    return dict(head=head)

@personal.route("/my_items",methods=['GET', 'POST'])
def my_items():
    template_name='my_items'
    book=Book.query.filter_by(user_id=current_user.id).all()

    return render_template("my_items.html",template_name=template_name,book=book)

@personal.route("/my_items/upload",methods=['GET', 'POST'])
def upload_book():
    form=CreateBookForm()
    template_name='upload'
    form.tag.choices = [(t.id, t.tag) for t in Tag.query.all()]
    if form.validate_on_submit():
        # 生成自訂檔名與路徑
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', str(current_user.id))
        os.makedirs(upload_folder, exist_ok=True)

        file = form.picture.data
        print(file)
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', str(current_user.id))
        os.makedirs(upload_folder, exist_ok=True)  # 如果不存在就創建
        if file:
            # 檢查副檔名
            ext = os.path.splitext(file.filename)[1].lower()
            print(ext)
            if ext not in ['.jpg', '.jpeg', '.png', '.gif']:
                flash("❌ 檔案格式不合法，只能上傳 JPG、PNG、GIF", "danger")
                return render_template("book.html", form=form)            # 用 secure_filename 避免危險字元
            ext = os.path.splitext(file.filename)[1]
            book_count = Book.query.filter_by(user_id=current_user.id).count() + 1
            filename = f"{book_count}{ext}"
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)

            # 存到資料庫的路徑要相對於 static
            picture_url = f"uploads/{current_user.id}/{filename}"
        else:
            picture_url = "images/default_book.jpg"  # 沒上傳時預設

        book=Book(
            picture=picture_url,
            name=form.name.data,
            price=int(form.price.data),
            statue_id=int(form.statue.data),
            auth=form.auth.data,
            descript=form.descript.data,
            user_id=current_user.id
        )
        db.session.add(book)
        db.session.commit()
        tag_list_str=form.tag.data
        for tag in tag_list_str:
            booktag=BookTag(
                book_id=book.id,
                tag_id=int(tag)
            )
            db.session.add(booktag)
            db.session.commit()
        bookrecord=BookRecord(
            statue_id=int(form.statue.data),
            book_id=book.id,
        )
        db.session.add(bookrecord)
        db.session.commit()
        flash("✅ 書籍新增成功", "success")
        return redirect(url_for('personal.upload_book'))
    elif request.method == "POST":
        # 只有 POST 且驗證失敗才 flash
        flash("書籍新增失敗", "danger")
    return render_template("book.html",form=form,template_name=template_name)

@personal.route("/my_items/revise/<int:book_id>", methods=['GET', 'POST'])
def revise_book(book_id):
    template_name = 'revise'
    book = Book.query.get_or_404(book_id)

    if book.user_id != current_user.id:
        flash("❌ 你沒有權限修改這本書", "danger")
        return redirect(url_for('personal.upload_book'))

    form = ReviseBookForm()
    form.tag.choices = [(t.id, t.tag) for t in Tag.query.all()]

    if request.method == 'GET':
        form.name.data = book.name
        form.price.data = book.price
        form.statue.data = str(book.statue_id)
        form.auth.data = book.auth
        form.descript.data = book.descript
        form.tag.data = [bt.tag_id for bt in BookTag.query.filter_by(book_id=book.id).all()]

    if form.validate_on_submit():

        print("✅ 表單驗證通過！正在更新資料...")
        file = form.picture.data 
        if file:
            ext = os.path.splitext(file.filename)[1].lower()
            if ext not in ['.jpg', '.jpeg', '.png', '.gif']:
                flash("❌ 檔案格式不合法", "danger")
                return render_template("book.html", form=form, book=book, template_name=template_name)

            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', str(current_user.id))
            os.makedirs(upload_folder, exist_ok=True)
            filename = f"{book.id}{ext}"
            file_path = os.path.join(upload_folder, filename)
            file.save(file_path)
            book.picture = f"uploads/{current_user.id}/{filename}"

        # 更新文字資料
        book.name = form.name.data if form.name.data else book.name
        if form.price.data:
            print(form.price.data)
            try:
                book.price = int(float(form.price.data))
            except ValueError:
                flash("價格必須是整數", "danger")
                return render_template("book_revise.html", form=form, book=book)


        book.statue_id = int(form.statue.data) if form.statue.data else book.statue_id
        book.auth = form.auth.data if form.auth.data else book.auth
        book.descript = form.descript.data if form.descript.data else book.descript
        tags=form.tag.data if form.tag.data else [bt.tag_id for bt in BookTag.query.filter_by(book_id=book.id).all()]
        # 更新標籤
        BookTag.query.filter_by(book_id=book.id).delete()
        for tag_id in tags:
            db.session.add(BookTag(book_id=book.id, tag_id=int(tag_id)))

        # 新增修改紀錄
        db.session.add(BookRecord(statue_id=int(form.statue.data), book_id=book.id))

        db.session.commit()
        flash("✅ 書籍修改成功", "success")
        return redirect(url_for('personal.revise_book', book_id=book_id))
    else:
        print("無成功驗證")
        print(form.errors)  # ← 看這裡是否有驗證錯誤

    return render_template("book_revise.html", form=form, book=book)

@personal.route("/return_previous_page")
def previous():

    return redirect(request.referrer or url_for('home.index'))


@personal.route("/my_items/delete/<int:book_id>", methods=['GET', 'POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)

    # 權限檢查
    if book.user_id != current_user.id:
        flash("❌ 你沒有權限刪除此書籍", "danger")
        return redirect(url_for('personal.upload_book'))

    # --- 刪除前相關關聯紀錄 ---
    # 刪除書籍的 tag 關聯
    BookTag.query.filter_by(book_id=book.id).delete()

    # 刪除書籍紀錄
    BookRecord.query.filter_by(book_id=book.id).delete()

    # 🆕 刪除收藏紀錄
    Favorite.query.filter_by(book_id=book.id).delete()  

    # --- 刪除圖片檔案（如果不是預設圖片）---
    if book.picture and not book.picture.endswith("default_book.jpg"):
        file_path = os.path.join(current_app.root_path, 'static', book.picture)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"⚠️ 無法刪除圖片：{e}")

    # --- 刪除書籍主體 ---
    db.session.delete(book)
    db.session.commit()

    flash("✅ 書籍已成功刪除", "success")
    return redirect(url_for('personal.my_items'))



@personal.route("/favorite/upload/<int:book_id>", methods=['POST'])
def favorite(book_id):
    # 檢查是否已收藏
    existing_fav = Favorite.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    
    if existing_fav:
        flash("⚠️ 你已經收藏過這本書！", "warning")
    else:
        fav = Favorite(user_id=current_user.id, book_id=book_id)
        db.session.add(fav)
        db.session.commit()
        flash("✅ 收藏成功！", "success")
    
    # 回到書籍詳情或上一頁
    return redirect(request.referrer or url_for('personal.book_detail', book_id=book_id))

@personal.route("/favorite/remove/<int:book_id>", methods=['POST'])
def unfavorite(book_id):
    fav = Favorite.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        flash("❌ 已移除收藏", "info")
    return redirect(request.referrer or url_for('home.detail', book_id=book_id))


@personal.route("/favorite", methods=['GET'])
def favorite_page():
    template_name = 'favorite'

    favorites = Favorite.query.filter_by(user_id=current_user.id).all()

    return render_template(
        "favorite.html",
        template_name=template_name,
        favorites=favorites
    )


@personal.route("/reviews", methods=['GET', 'POST'])
def reviews():
    template_name = 'reviews'

    # 查詢屬於當前使用者（賣家）的書籍評論
    reviews = BookReview.query.filter_by(user_id=current_user.id).order_by(BookReview.time.desc()).all()

    # 計算平均星等
    if reviews:
        avg_star = sum([r.star for r in reviews]) / len(reviews)
    else:
        avg_star = 0

    return render_template("reviews.html",
                           template_name=template_name,
                           reviews=reviews,
                           avg_star=avg_star)