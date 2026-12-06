import os

from pyramid.config import Configurator
from pyramid.events import NewResponse


def add_cors_headers(event):
    origin = event.request.headers.get("Origin")
    event.response.headers.add("Vary", "Origin")
    if origin == event.request.registry.settings["cors.origin"]:
        event.response.headers.update({
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        })


def main(global_config, **settings):
    with Configurator(settings=settings) as config:
        config.include(".database")
        settings = config.get_settings()
        settings.setdefault("cors.origin", os.getenv("CORS_ORIGIN", "http://localhost:5173"))
        config.add_subscriber(add_cors_headers, NewResponse)
        config.include(".routes")
        config.scan(".views")
        return config.make_wsgi_app()
