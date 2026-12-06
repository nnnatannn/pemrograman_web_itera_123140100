from pyramid.httpexceptions import HTTPNoContent
from pyramid.view import view_config

from ..schemas.category import CategorySchema
from ..services import category as service
from .common import read_payload, route_id


@view_config(route_name="categories", request_method="GET", renderer="json")
def list_categories(request):
    return CategorySchema(many=True).dump(service.list_categories(request.dbsession))


@view_config(route_name="categories", request_method="POST", renderer="json")
def create_category(request):
    schema = CategorySchema()
    category = service.save_category(request.dbsession, read_payload(request, schema))
    request.response.status_int = 201
    request.response.location = request.route_url("category", id=category.id)
    return schema.dump(category)


@view_config(route_name="category", request_method="GET", renderer="json")
def get_category(request):
    category = service.get_category(request.dbsession, route_id(request))
    return CategorySchema().dump(category)


@view_config(route_name="category", request_method="PUT", renderer="json")
def update_category(request):
    schema = CategorySchema()
    category = service.get_category(request.dbsession, route_id(request))
    values = read_payload(request, schema, partial=True)
    return schema.dump(service.save_category(request.dbsession, values, category))


@view_config(route_name="category", request_method="DELETE")
def delete_category(request):
    category = service.get_category(request.dbsession, route_id(request))
    service.delete_category(request.dbsession, category)
    return HTTPNoContent()
