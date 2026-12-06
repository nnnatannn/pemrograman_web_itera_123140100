from pyramid.httpexceptions import HTTPNoContent
from pyramid.view import view_config

from ..schemas.book import BookSchema
from ..services import book as service
from .common import read_payload, route_id


@view_config(route_name="books", request_method="GET", renderer="json")
def list_books(request):
    return BookSchema(many=True).dump(service.list_books(request.dbsession))


@view_config(route_name="books", request_method="POST", renderer="json")
def create_book(request):
    schema = BookSchema()
    book = service.save_book(request.dbsession, read_payload(request, schema))
    request.response.status_int = 201
    request.response.location = request.route_url("book", id=book.id)
    return schema.dump(book)


@view_config(route_name="book", request_method="GET", renderer="json")
def get_book(request):
    book = service.get_book(request.dbsession, route_id(request))
    return BookSchema().dump(book)


@view_config(route_name="book", request_method="PUT", renderer="json")
def update_book(request):
    schema = BookSchema()
    book = service.get_book(request.dbsession, route_id(request))
    values = read_payload(request, schema, partial=True)
    return schema.dump(service.save_book(request.dbsession, values, book))


@view_config(route_name="book", request_method="DELETE")
def delete_book(request):
    book = service.get_book(request.dbsession, route_id(request))
    service.delete_book(request.dbsession, book)
    return HTTPNoContent()
