from __future__ import annotations

from src.pyspark.helpers.pii import mask_email, mask_phone, sha256_hex


def test_sha256_of_none_is_none():
    assert sha256_hex(None) is None


def test_sha256_stable_for_same_input():
    assert sha256_hex("alice") == sha256_hex("alice")
    assert sha256_hex("alice") != sha256_hex("bob")


def test_mask_email_preserves_domain():
    masked = mask_email("alice@example.com")
    assert masked is not None
    assert masked.endswith("@example.com")
    assert "alice" not in masked


def test_mask_email_returns_none_for_invalid():
    assert mask_email("notanemail") is None
    assert mask_email(None) is None


def test_mask_phone_keeps_last_four():
    assert mask_phone("+1-555-123-4567") == "***-4567"


def test_mask_phone_short_returns_stars():
    # "abc12" has only 2 digits — below the 4-digit threshold
    assert mask_phone("abc12") == "****"
    assert mask_phone("12") == "****"
    assert mask_phone(None) is None
    assert mask_phone("") is None
