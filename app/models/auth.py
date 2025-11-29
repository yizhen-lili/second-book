from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Float
from flask_login import UserMixin
from app.extension import db

# ---------------------------
# 使用者資料表
# ---------------------------
class User(db.Model, UserMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    account: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    gender: Mapped[Optional[str]] = mapped_column(String(5))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    personal_desc: Mapped[Optional[str]] = mapped_column(Text)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    head_id: Mapped[Optional[int]] = mapped_column(ForeignKey("head_pictures.id"))
    delivery_id: Mapped[Optional[int]] = mapped_column(ForeignKey("deliveries.id"))

    head_picture: Mapped["HeadPicture"] = relationship("HeadPicture", back_populates="users")
    delivery: Mapped["Delivery"] = relationship("Delivery", back_populates="users")

    books: Mapped[list["Book"]] = relationship("Book", back_populates="user")
    user_reviews: Mapped[list["UserReview"]] = relationship("UserReview", foreign_keys="UserReview.user_id", back_populates="user")
    reviews_received: Mapped[list["UserReview"]] = relationship("UserReview", foreign_keys="UserReview.review_user_id", back_populates="review_user")
    favorites: Mapped[list["Favorite"]] = relationship("Favorite", back_populates="user")
    def __repr__(self):
        return f"<User {self.username}>"

# ---------------------------
# 運送方式資料表
# ---------------------------
class Delivery(db.Model):
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    delivery: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship("User", back_populates="delivery")

    def __repr__(self):
        return f"<Delivery {self.delivery}>"

# ---------------------------
# 頭像圖片資料表
# ---------------------------
class HeadPicture(db.Model):
    __tablename__ = "head_pictures"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    picture: Mapped[str] = mapped_column(String(255), nullable=False)

    users: Mapped[list["User"]] = relationship("User", back_populates="head_picture")

    def __repr__(self):
        return f"<HeadPicture {self.picture}>"

# ---------------------------
# 使用者評價表
# ---------------------------
class UserReview(db.Model):
    __tablename__ = "userreview"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    review_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    review: Mapped[str] = mapped_column(Text)
    star: Mapped[int] = mapped_column(Integer)
    time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship("User", foreign_keys=[user_id], back_populates="user_reviews")
    review_user: Mapped["User"] = relationship("User", foreign_keys=[review_user_id], back_populates="reviews_received")

# ---------------------------
# 書籍資料表
# ---------------------------
class Book(db.Model):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    picture: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float)
    statue_id: Mapped[int] = mapped_column(ForeignKey("statue.id"))
    auth: Mapped[str] = mapped_column(String(50))
    descript: Mapped[Optional[str]] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    # 關聯
    user: Mapped["User"] = relationship("User", back_populates="books")
    statue: Mapped["Statue"] = relationship("Statue", back_populates="books")
    book_reviews = relationship("BookReview", back_populates="book", cascade="all, delete-orphan")
    book_records: Mapped[list["BookRecord"]] = relationship("BookRecord", back_populates="book")
    favorites: Mapped[list["Favorite"]] = relationship(
        "Favorite",
        back_populates="book",
        cascade="all, delete-orphan"
    )
    # 多對多：Book ↔ Tag
    tags: Mapped[list["Tag"]] = relationship(
        "Tag",
        secondary="booktag",
        back_populates="books"
    )



class Favorite(db.Model):
    __tablename__ = "favorite"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"), nullable=False)

    # 關聯
    user: Mapped["User"] = relationship("User", back_populates="favorites")
    book: Mapped["Book"] = relationship("Book", back_populates="favorites")




# ---------------------------
# 標籤表
# ---------------------------

class Category(db.Model):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    # 一對多關聯：Category -> Tags
    tags: Mapped[list["Tag"]] = relationship("Tag", back_populates="category")


class Tag(db.Model):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tag: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"))  # 外鍵指向 Category

    category: Mapped["Category"] = relationship("Category", back_populates="tags")

    books: Mapped[list["Book"]] = relationship(
        "Book",
        secondary="booktag",
        back_populates="tags"
    )

class BookTag(db.Model):
    __tablename__ = "booktag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    tag_id: Mapped[int] = mapped_column(ForeignKey("tag.id"))


# ---------------------------
# 書籍狀態表
# ---------------------------
class Statue(db.Model):
    __tablename__ = "statue"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    statue: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    books: Mapped[list["Book"]] = relationship("Book", back_populates="statue")

# ---------------------------
# 書籍紀錄表
# ---------------------------
class BookRecord(db.Model):
    __tablename__ = "bookrecord"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    statue_id: Mapped[int] = mapped_column(ForeignKey("statue.id"))
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    book: Mapped["Book"] = relationship("Book", back_populates="book_records")
    statue: Mapped["Statue"] = relationship("Statue")

# ---------------------------
# 書籍評論表
# ---------------------------
class BookReview(db.Model):
    __tablename__ = "bookreview"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    client_id:Mapped[int] = mapped_column(ForeignKey("users.id"))
    star: Mapped[int] = mapped_column(Integer)
    review: Mapped[str] = mapped_column(Text)
    time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    book: Mapped["Book"] = relationship("Book", back_populates="book_reviews")
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])       # 書主
    client: Mapped["User"] = relationship("User", foreign_keys=[client_id])   # 評價者