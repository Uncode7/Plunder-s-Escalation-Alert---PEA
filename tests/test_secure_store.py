from app.secure_store import protect_secret, unprotect_secret


def test_protected_secret_roundtrip() -> None:
    protected = protect_secret("refresh-token-example")
    assert protected != "refresh-token-example"
    assert unprotect_secret(protected) == "refresh-token-example"
