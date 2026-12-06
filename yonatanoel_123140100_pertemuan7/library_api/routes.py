def includeme(config):
    config.add_route("home", "/", request_method="GET")
    config.add_route("preflight", "/api/v1/*path", request_method="OPTIONS")
    config.add_route("categories", "/api/v1/categories")
    config.add_route("category", r"/api/v1/categories/{id:[0-9]+}")
    config.add_route("books", "/api/v1/books")
    config.add_route("book", r"/api/v1/books/{id:[0-9]+}")
