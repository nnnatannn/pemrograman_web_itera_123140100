from sqlalchemy import select
from sqlalchemy.exc import IntegrityError


class ConflictError(Exception):
    def __init__(self, field, message):
        self.errors = {field: [message]}
        super().__init__(message)


class CategoryReferenceError(ConflictError):
    def __init__(self):
        super().__init__("category_id", "Kategori terkait tidak tersedia.")


class NotFoundError(Exception):
    pass


def list_records(session, model):
    return session.scalars(select(model).order_by(model.id)).all()


def get_record(session, model, record_id):
    record = session.get(model, record_id)
    if record is None:
        raise NotFoundError("Data tidak ditemukan.")
    return record


def flush(session, conflicts):
    """Translate integrity failures the caller can resolve."""
    try:
        session.flush()
    except IntegrityError as error:
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        reason = constraint or str(error.orig)
        if reason in conflicts:
            raise conflicts[reason] from error
        raise
