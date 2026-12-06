from sqlalchemy import select

from ..models import Book, Category
from .common import ConflictError, flush, get_record, list_records


def list_categories(session):
    return list_records(session, Category)


def get_category(session, category_id):
    return get_record(session, Category, category_id)


def save_category(session, data, category=None):
    if category is None:
        category = Category(**data)
        session.add(category)
    else:
        for field, value in data.items():
            setattr(category, field, value)

    duplicate = ConflictError("name", "Nama kategori sudah digunakan.")
    flush(session, {
        "uq_categories_name": duplicate,
        "UNIQUE constraint failed: categories.name": duplicate,
    })
    return category


def delete_category(session, category):
    occupied = ConflictError("category_id", "Pindahkan atau hapus buku dalam kategori ini terlebih dahulu.")
    if session.scalar(select(Book.id).where(Book.category_id == category.id).limit(1)) is not None:
        raise occupied
    session.delete(category)
    flush(session, {
        "fk_books_category_id_categories": occupied,
        "FOREIGN KEY constraint failed": occupied,
    })
