from . import home
from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from flask_login import current_user
from app.servise.method import get_categories
from app.models.auth import Book,User,BookReview,HeadPicture,Tag
from app.routes.personal.form import ReviewForm
from app.routes.auth.form import RegisterSecond
from app.extension import db


@home.app_context_processor
def inject_categories():
    return dict(categories=get_categories())

@home.context_processor
def inject_user_head():
    head = session.get('user', {}).get('head', None)
    return dict(head=head)

@home.route("/detail/<int:book_id>",methods=['GET', 'POST'])
def detail(book_id):
    book = Book.query.get_or_404(book_id)
    seller=User.query.filter_by(id=book.user_id).first()
    
    form=ReviewForm()
    if form.validate_on_submit():
        review=BookReview(
            book_id=book_id,
            user_id=seller.id,
            client_id=current_user.id,
            star=int(form.star.data),
            review=form.review.data
        )
        db.session.add(review)
        db.session.commit()
        flash("✅ 評論已上傳！", "success")
        return redirect(url_for('home.detail',book_id=book_id))
    # 取得該書所有評論，依時間倒序
    reviews = BookReview.query.filter_by(book_id=book.id).order_by(BookReview.time.desc()).all()

    # 計算平均星等
    avg_star = round(sum([r.star for r in reviews])/len(reviews), 1) if reviews else 0

    return render_template(
        "detail.html",
        book=book,
        seller=seller,
        form=form,
        reviews=reviews,
        avg_star=avg_star
    )


@home.route("/")
def index():
    keyword = request.args.get("keyword", "")
    category_id = request.args.get("category")
    tag_ids = request.args.getlist("tag")  # 支援多選
    head = session.get('user', {}).get('head')

    query = Book.query

    # 書名搜尋
    if keyword:
        query = query.filter(Book.name.ilike(f"%{keyword}%"))

    # 類別搜尋（透過 tag.category_id）
    if category_id:
        query = query.join(Book.tags).filter(Tag.category_id == category_id)

    # 多標籤搜尋
    if tag_ids:
        query = query.join(Book.tags).filter(Tag.id.in_(tag_ids))

    # 過濾只顯示上架（statue_id=1）的書籍
    books = query.filter(Book.statue_id == 1).distinct().all()

    categories = get_categories()

    return render_template("home.html", books=books, categories=categories, head=head)

@home.route("/seller/information/<string:seller_name>",methods=['GET', 'POST'])
def seller_information(seller_name):
    seller=User.query.filter_by(username=seller_name).first()
    books=Book.query.filter_by(user_id=seller.id).all()
    return render_template("seller_information.html", books=books, seller=seller)




@home.route("/personal")
def personal():
    return redirect(url_for("personal.my_items"))

@home.route("/member_info", methods=['GET', 'POST'])
def member_info():
    form = RegisterSecond()
    
    # 取得使用者目前資料，用於預設值
    user = current_user

    # 頭像選項
    head_pictures = HeadPicture.query.all()
    form.head.choices = [(str(h.id), h.picture.split("app\\static\\")[-1].replace("\\", "/")) for h in head_pictures]

    # 預設值
    if request.method == "GET":
        form.gender.data = user.gender
        form.phone.data = user.phone
        form.personal_desc.data = user.personal_desc
        form.delivery.data = str(user.delivery.delivery)  # 假設 user.delivery 存的是 1/2/3
        form.head.data = str(user.head_id) if user.head_id else None

    if form.validate_on_submit():
        # 更新會員資料
        user.gender = form.gender.data
        user.phone = form.phone.data
        user.personal_desc = form.personal_desc.data
        user.delivery_id = int(form.delivery.data) if form.delivery.data else None
        user.head_id = int(form.head.data) if form.head.data else None
        head_url=user.head_picture.picture.split("app\\static\\")[-1].replace("\\", "/")
        session['user']={'head':head_url}
        db.session.commit()
        flash("✅ 資料修改成功！", "success")
        return redirect(url_for('home.member_info'))

    return render_template("member_info.html", form=form)


