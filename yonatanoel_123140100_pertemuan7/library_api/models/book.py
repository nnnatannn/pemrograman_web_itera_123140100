from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import BaseModel
from .category import Category


class Book(BaseModel):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("publication_year BETWEEN 1 AND 9999", name="publication_year_range"),
    )

    code: Mapped[str] = mapped_column(String(24), unique=True)
    title: Mapped[str] = mapped_column(String(150))
    author: Mapped[str] = mapped_column(String(100))
    publication_year: Mapped[int]
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), index=True
    )
    category: Mapped[Category] = relationship(back_populates="books")
