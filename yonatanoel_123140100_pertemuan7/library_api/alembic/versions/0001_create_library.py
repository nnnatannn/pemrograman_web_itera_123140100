"""Create categories and books with a required category reference."""

import sqlalchemy as sa
from alembic import op

revision = "0001_create_library"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("description", sa.String(300)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_categories")),
        sa.UniqueConstraint("name", name=op.f("uq_categories_name")),
    )
    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(24), nullable=False),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("author", sa.String(100), nullable=False),
        sa.Column("publication_year", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_books")),
        sa.UniqueConstraint("code", name=op.f("uq_books_code")),
        sa.ForeignKeyConstraint(
            ["category_id"], ["categories.id"],
            name=op.f("fk_books_category_id_categories"), ondelete="RESTRICT",
        ),
        sa.CheckConstraint(
            "publication_year BETWEEN 1 AND 9999", name=op.f("ck_books_publication_year_range")
        ),
    )
    op.create_index(op.f("ix_books_category_id"), "books", ["category_id"])


def downgrade():
    op.drop_index(op.f("ix_books_category_id"), table_name="books")
    op.drop_table("books")
    op.drop_table("categories")
