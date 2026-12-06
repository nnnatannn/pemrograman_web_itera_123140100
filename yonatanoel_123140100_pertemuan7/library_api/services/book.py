from sqlalchemy import select
from sqlalchemy.orm import joinedload

from ..models import Book, Category
from .common import CategoryReferenceError, ConflictError, flush, get_record


def list_books(session):
    query = select(Book).options(joinedload(Book.category)).order_by(Book.id)
    return session.scalars(query).all()


def get_book(session, book_id):
    return get_record(session, Book, book_id)


def save_book(session, data, book=None):
    if "category_id" in data and session.get(Category, data["category_id"]) is None:
        raise CategoryReferenceError()
    if book is None:
        book = Book(**data)
        session.add(book)
    else:
        for field, value in data.items():
            setattr(book, field, value)

    duplicate = ConflictError("code", "Kode buku sudah digunakan.")
    unavailable_category = CategoryReferenceError()
    flush(session, {
        "uq_books_code": duplicate,
        "UNIQUE constraint failed: books.code": duplicate,
        "fk_books_category_id_categories": unavailable_category,
        "FOREIGN KEY constraint failed": unavailable_category,
    })
    return book


def delete_book(session, book):
    session.delete(book)
    session.flush()
