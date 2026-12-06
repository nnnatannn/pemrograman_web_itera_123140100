from marshmallow import ValidationError, fields, pre_load, validate

from .category import CategorySummarySchema, RecordSchema


class JsonInteger(fields.Integer):
    def _deserialize(self, value, attr, data, **kwargs):
        if type(value) is not int:
            raise ValidationError("Masukkan bilangan bulat.")
        return super()._deserialize(value, attr, data, **kwargs)


class BookSchema(RecordSchema):
    code = fields.String(required=True, validate=validate.Regexp(r"^[A-Z0-9-]{3,24}\Z"))
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    author = fields.String(required=True, validate=validate.Length(min=2, max=100))
    publication_year = JsonInteger(required=True, validate=validate.Range(min=1, max=9999))
    category_id = JsonInteger(required=True, validate=validate.Range(min=1, max=2147483647))
    category = fields.Nested(CategorySummarySchema, dump_only=True)

    @pre_load
    def uppercase_code(self, data, **kwargs):
        if isinstance(data, dict) and isinstance(data.get("code"), str):
            return {**data, "code": data["code"].strip().upper()}
        return data
