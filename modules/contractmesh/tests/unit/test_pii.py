from contractmesh.core.pii import scrub_json, scrub_text


def test_scrub_text_redacts_email():
    assert "[REDACTED_EMAIL]" in scrub_text("reach me at jane@example.com")


def test_scrub_text_redacts_ssn():
    assert "[REDACTED_SSN]" in scrub_text("ssn 123-45-6789 on file")


def test_scrub_text_redacts_phone():
    assert "[REDACTED_PHONE]" in scrub_text("call 555-123-4567")


def test_scrub_json_recurses_lists_and_dicts():
    payload = {"contacts": [{"email": "a@b.com"}, {"email": "c@d.com"}], "count": 2}
    scrubbed = scrub_json(payload)
    assert scrubbed["contacts"][0]["email"] == "[REDACTED_EMAIL]"
    assert scrubbed["contacts"][1]["email"] == "[REDACTED_EMAIL]"
    assert scrubbed["count"] == 2


def test_scrub_json_passes_through_none():
    assert scrub_json(None) is None
