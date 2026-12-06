from marshmallow import Schema, fields, pre_load, validate


class RecordSchema(Schema):
    id = fields.Integer(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_text(self, data, **kwargs):
        if isinstance(data, dict):
            return {key: value.strip() if isinstance(value, str) else value for key, value in data.items()}
        return data


class CategorySummarySchema(Schema):
    id = fields.Integer()
    name = fields.String()


class CategorySchema(RecordSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=80))
    description = fields.String(allow_none=True, validate=validate.Length(max=300))
