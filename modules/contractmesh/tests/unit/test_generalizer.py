from contractmesh.core.inference.generalizer import generalize, generalize_endpoint, schema_hash


def test_generalize_infers_required_from_common_fields():
    samples = [
        {"id": "1", "email": "a@example.com"},
        {"id": "2", "email": "b@example.com"},
        {"id": "3", "email": "c@example.com"},
    ]
    schema = generalize(samples)
    assert set(schema["required"]) == {"id", "email"}


def test_generalize_field_missing_in_one_sample_is_not_required():
    samples = [
        {"id": "1", "email": "a@example.com"},
        {"id": "2"},
        {"id": "3", "email": "c@example.com"},
    ]
    schema = generalize(samples)
    assert schema["required"] == ["id"]


def test_generalize_infers_type_union_across_samples():
    samples = [{"value": "a"}, {"value": 1}]
    schema = generalize(samples)
    value_type = schema["properties"]["value"]["type"]
    types = set(value_type) if isinstance(value_type, list) else {value_type}
    assert types == {"string", "integer"}


def test_generalize_endpoint_combines_request_and_response():
    result = generalize_endpoint([{"a": 1}], [{"b": "x"}])
    assert "a" in result["request"]["properties"]
    assert "b" in result["response"]["properties"]


def test_schema_hash_is_stable_and_order_independent():
    schema_a = {"type": "object", "properties": {"a": {}, "b": {}}}
    schema_b = {"properties": {"b": {}, "a": {}}, "type": "object"}
    assert schema_hash(schema_a) == schema_hash(schema_b)


def test_schema_hash_changes_when_schema_changes():
    schema_a = {"type": "object", "properties": {"a": {"type": "string"}}}
    schema_b = {"type": "object", "properties": {"a": {"type": "integer"}}}
    assert schema_hash(schema_a) != schema_hash(schema_b)


def test_generalize_skips_none_samples():
    schema = generalize([None, None])
    assert schema.get("properties", {}) == {}
