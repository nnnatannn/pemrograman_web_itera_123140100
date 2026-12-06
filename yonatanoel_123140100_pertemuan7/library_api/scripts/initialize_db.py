from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from ..database import database_url
from ..models import Book, Category


def main():
    catalog = {
        "Teknologi": (
            ("TECH-001", "Python Crash Course", "Eric Matthes", 2023),
            ("TECH-002", "Designing Data-Intensive Applications", "Martin Kleppmann", 2017),
        ),
        "Fiksi": (
            ("FIK-001", "Laskar Pelangi", "Andrea Hirata", 2005),
            ("FIK-002", "Bumi Manusia", "Pramoedya Ananta Toer", 1980),
        ),
    }

    engine = create_engine(database_url())
    try:
        with Session(engine) as session, session.begin():
            for name, books in catalog.items():
                category = session.scalar(select(Category).where(Category.name == name))
                if category is None:
                    category = Category(name=name)
                    session.add(category)
                for code, title, author, year in books:
                    if session.scalar(select(Book.id).where(Book.code == code)) is None:
                        session.add(Book(
                            code=code, title=title, author=author,
                            publication_year=year, category=category,
                        ))
    finally:
        engine.dispose()
    print("Data contoh diperiksa dan data yang belum ada ditambahkan.")


if __name__ == "__main__":
    main()
