from opcortex_contractmesh.pii import scrub_json, scrub_text


def test_scrub_text_redacts_email():
    assert "[REDACTED_EMAIL]" in scrub_text("contact me at jane@example.com please")


def test_scrub_text_redacts_ssn():
    assert "[REDACTED_SSN]" in scrub_text("ssn: 123-45-6789")


def test_scrub_json_recurses_nested_structures():
    payload = {
        "user": {"email": "a@b.com", "notes": ["call 555-123-4567"]},
        "count": 3,
    }
    scrubbed = scrub_json(payload)
    assert scrubbed["user"]["email"] == "[REDACTED_EMAIL]"
    assert "[REDACTED_PHONE]" in scrubbed["user"]["notes"][0]
    assert scrubbed["count"] == 3
