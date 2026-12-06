from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent
from pyramid.view import view_config, view_defaults

from ..services.common import CategoryReferenceError, ConflictError, NotFoundError


def read_payload(request, schema, partial=False):
    try:
        payload = request.json_body
    except (ValueError, UnicodeError) as error:
        raise HTTPBadRequest(json={"errors": {"body": ["Kirim JSON yang valid."]}}) from error

    if not isinstance(payload, dict) or (partial and not payload):
        raise HTTPBadRequest(json={"errors": {"body": ["Kirim objek JSON yang berisi data."]}})

    try:
        return schema.load(payload, partial=partial)
    except ValidationError as error:
        raise HTTPBadRequest(json={"errors": error.messages}) from error


def route_id(request):
    raw_id = request.matchdict["id"].lstrip("0")
    if not raw_id or len(raw_id) > 10 or int(raw_id) > 2147483647:
        raise NotFoundError("Data tidak ditemukan.")
    return int(raw_id)


@view_config(route_name="home", renderer="json")
def home(request):
    return {"status": "ok", "service": "Library API", "base_path": "/api/v1"}


@view_config(route_name="preflight")
def preflight(request):
    return HTTPNoContent()


@view_defaults(renderer="json")
class ErrorViews:
    def __init__(self, error, request):
        self.error = error
        self.request = request

    @view_config(context=CategoryReferenceError)
    def invalid_category(self):
        self.request.response.status_int = 400
        return {"errors": self.error.errors}

    @view_config(context=ConflictError)
    def conflict(self):
        self.request.response.status_int = 409
        return {"errors": self.error.errors}

    @view_config(context=NotFoundError)
    def not_found(self):
        self.request.response.status_int = 404
        return {"errors": {"id": [str(self.error)]}}
