from app.extension import cache,db
from app.models.auth import Category


@cache.cached(timeout=None, key_prefix='book_categories')
def get_categories():
    # 預加載 tags 避免 N+1 問題
    return Category.query.options(db.joinedload(Category.tags)).all()