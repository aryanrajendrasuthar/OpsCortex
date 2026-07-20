from contractmesh.core.inference.classifier import classify


def _schema(request_props=None, request_required=None, response_props=None, response_required=None):
    return {
        "request": {
            "type": "object",
            "properties": request_props or {},
            "required": request_required or [],
        },
        "response": {
            "type": "object",
            "properties": response_props or {},
            "required": response_required or [],
        },
    }


def test_baseline_has_no_violations():
    new = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    assert classify(None, new) == []


def test_removed_field_is_always_breaking():
    old = _schema(
        response_props={"id": {"type": "string"}, "email": {"type": "string"}},
        response_required=["id"],
    )
    new = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "response.email" and c.severity == "breaking" for c in changes)


def test_new_optional_response_field_is_additive():
    old = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    new = _schema(
        response_props={"id": {"type": "string"}, "note": {"type": "string"}},
        response_required=["id"],
    )
    changes = classify(old, new)
    assert not any(c.field_path == "response.note" and c.severity == "breaking" for c in changes)
    assert any(c.field_path == "response.note" and c.severity == "additive" for c in changes)


def test_new_required_request_field_is_breaking():
    old = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    new = _schema(
        request_props={"id": {"type": "string"}, "token": {"type": "string"}},
        request_required=["id", "token"],
    )
    changes = classify(old, new)
    assert any(c.field_path == "request.token" and c.severity == "breaking" for c in changes)


def test_new_optional_request_field_is_additive():
    old = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    new = _schema(
        request_props={"id": {"type": "string"}, "note": {"type": "string"}},
        request_required=["id"],
    )
    changes = classify(old, new)
    assert any(
        c.field_path == "request.note" and c.severity == "additive" for c in changes
    )


def test_response_field_required_to_optional_is_breaking():
    old = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    new = _schema(response_props={"id": {"type": "string"}}, response_required=[])
    changes = classify(old, new)
    assert any(c.field_path == "response.id" and c.severity == "breaking" for c in changes)


def test_request_field_required_to_optional_is_additive():
    old = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    new = _schema(request_props={"id": {"type": "string"}}, request_required=[])
    changes = classify(old, new)
    assert any(c.field_path == "request.id" and c.severity == "additive" for c in changes)


def test_request_field_optional_to_required_is_breaking():
    old = _schema(request_props={"id": {"type": "string"}}, request_required=[])
    new = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "request.id" and c.severity == "breaking" for c in changes)


def test_response_field_optional_to_required_is_additive():
    old = _schema(response_props={"id": {"type": "string"}}, response_required=[])
    new = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "response.id" and c.severity == "additive" for c in changes)


def test_response_type_widening_is_breaking():
    old = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    new = _schema(response_props={"id": {"type": ["string", "null"]}}, response_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "response.id" and c.severity == "breaking" for c in changes)


def test_response_type_narrowing_is_additive():
    old = _schema(response_props={"id": {"type": ["string", "null"]}}, response_required=["id"])
    new = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "response.id" and c.severity == "additive" for c in changes)


def test_request_type_narrowing_is_breaking():
    old = _schema(request_props={"id": {"type": ["string", "integer"]}}, request_required=["id"])
    new = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "request.id" and c.severity == "breaking" for c in changes)


def test_request_type_widening_is_additive():
    old = _schema(request_props={"id": {"type": "string"}}, request_required=["id"])
    new = _schema(request_props={"id": {"type": ["string", "integer"]}}, request_required=["id"])
    changes = classify(old, new)
    assert any(c.field_path == "request.id" and c.severity == "additive" for c in changes)


def test_strict_nullability_flag_ignores_null_changes():
    old = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    new = _schema(response_props={"id": {"type": ["string", "null"]}}, response_required=["id"])
    changes = classify(old, new, strict_nullability=False)
    assert changes == []


def test_nested_object_field_removal_is_detected():
    old = _schema(
        response_props={
            "customer": {
                "type": "object",
                "properties": {"email": {"type": "string"}},
                "required": ["email"],
            }
        },
        response_required=["customer"],
    )
    new = _schema(
        response_props={"customer": {"type": "object", "properties": {}, "required": []}},
        response_required=["customer"],
    )
    changes = classify(old, new)
    assert any(c.field_path == "response.customer.email" for c in changes)


def test_array_items_field_removal_is_detected():
    old = _schema(
        response_props={
            "orders": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"id": {"type": "string"}},
                    "required": ["id"],
                },
            }
        }
    )
    empty_item_schema = {"type": "object", "properties": {}, "required": []}
    new = _schema(response_props={"orders": {"type": "array", "items": empty_item_schema}})
    changes = classify(old, new)
    assert any(c.field_path == "response.orders[].id" for c in changes)


def test_unchanged_schema_produces_no_changes():
    schema = _schema(response_props={"id": {"type": "string"}}, response_required=["id"])
    assert classify(schema, schema) == []
