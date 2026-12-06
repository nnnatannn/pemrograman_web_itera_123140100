import pytest


CATEGORIES = "/api/v1/categories"
BOOKS = "/api/v1/books"


def create_category(app, name="Teknologi"):
    return app.post_json(CATEGORIES, {"name": name}, status=201).json


def book_payload(category_id, /, **overrides):
    return {
        "code": "TEC-101",
        "title": "Dasar Pemrograman",
        "author": "Rina Putri",
        "publication_year": 2024,
        "category_id": category_id,
        **overrides,
    }


def test_category_crud(app):
    assert app.get(CATEGORIES).json == []
    category = create_category(app, "  Teknologi  ")
    url = f"{CATEGORIES}/{category['id']}"
    assert category["name"] == "Teknologi"
    assert "created_at" in category
    assert app.get(CATEGORIES).json == [category]
    assert app.get(url).json == category
    updated = app.put_json(url, {"description": "Buku komputer"}).json
    assert updated["description"] == "Buku komputer"
    assert updated["name"] == "Teknologi"
    assert app.delete(url, status=204).body == b""
    app.get(url, status=404)
    assert app.get(CATEGORIES).json == []


def test_book_crud_and_category_relationship(app):
    category = create_category(app)
    assert app.get(BOOKS).json == []
    response = app.post_json(BOOKS, book_payload(category["id"], code=" tec-101 "), status=201)
    book = response.json
    assert book["code"] == "TEC-101"
    assert book["category"] == {"id": category["id"], "name": "Teknologi"}
    assert app.get(BOOKS).json == [book]
    url = f"{BOOKS}/{book['id']}"
    assert response.location.endswith(url)
    assert app.get(url).json == book
    fiction = create_category(app, "Fiksi")
    updated = app.put_json(url, {"category_id": fiction["id"], "publication_year": 2025}).json
    assert updated["category"]["name"] == "Fiksi"
    assert updated["publication_year"] == 2025
    assert updated["code"] == book["code"]
    app.delete(url, status=204)
    app.get(url, status=404)
    assert app.get(BOOKS).json == []


@pytest.mark.parametrize("field,value", [
    ("title", "   "),
    ("publication_year", -1),
    ("publication_year", True),
    ("publication_year", "2024"),
    ("code", "tec 101"),
    ("category_id", 999),
    ("id", 10),
])
def test_book_validation(app, field, value):
    category = create_category(app)
    response = app.post_json(BOOKS, book_payload(category["id"], **{field: value}), status=400)
    assert field in response.json["errors"]
    assert app.get(BOOKS).json == []


def test_rejects_malformed_json_and_empty_update(app):
    response = app.post(CATEGORIES, "{", content_type="application/json", status=400)
    assert "body" in response.json["errors"]
    assert "body" in app.post_json(CATEGORIES, [], status=400).json["errors"]
    category = create_category(app)
    assert "body" in app.put_json(f"{CATEGORIES}/{category['id']}", {}, status=400).json["errors"]


def test_duplicate_rollback(app):
    category = create_category(app)
    assert "name" in app.post_json(CATEGORIES, {"name": "Teknologi"}, status=409).json["errors"]
    payload = book_payload(category["id"])
    app.post_json(BOOKS, payload, status=201)
    assert "code" in app.post_json(BOOKS, payload, status=409).json["errors"]
    another = app.post_json(BOOKS, {**payload, "code": "TEC-102"}, status=201).json
    url = f"{BOOKS}/{another['id']}"
    app.put_json(url, {"code": "TEC-101", "title": "Percobaan"}, status=409)
    assert app.get(url).json["title"] == payload["title"]
    assert len(app.get(BOOKS).json) == 2


def test_category_delete_restricted_until_book_removed(app):
    category = create_category(app)
    book = app.post_json(BOOKS, book_payload(category["id"]), status=201).json
    url = f"{CATEGORIES}/{category['id']}"
    assert "category_id" in app.delete(url, status=409).json["errors"]
    assert app.get(url).json == category
    app.delete(f"{BOOKS}/{book['id']}", status=204)
    app.delete(url, status=204)


def test_cors_preflight_and_error_response(app):
    origin = {"Origin": "http://localhost:5173"}
    response = app.options(BOOKS, headers={**origin, "Access-Control-Request-Method": "POST"}, status=204)
    assert response.headers["Access-Control-Allow-Origin"] == origin["Origin"]
    assert "POST" in response.headers["Access-Control-Allow-Methods"]
    assert app.post_json(BOOKS, {}, headers=origin, status=400).headers["Access-Control-Allow-Origin"]
    assert "Access-Control-Allow-Origin" not in app.get(BOOKS, headers={"Origin": "http://localhost:3000"}).headers


def test_id_out_of_range(app):
    for method in ("get", "delete"):
        getattr(app, method)(f"{BOOKS}/2147483648", status=404)
