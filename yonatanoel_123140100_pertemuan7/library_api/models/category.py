from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import BaseModel


class Category(BaseModel):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(80), unique=True)
    description = mapped_column(String(300), nullable=True)
    books: Mapped[list["Book"]] = relationship(back_populates="category", passive_deletes="all")
