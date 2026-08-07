import base64
import json
import socket
import threading
import time

import pytest
import requests
from urllib.parse import parse_qs, urlparse
from urllib.request import urlopen

from app.esi import (
    ESI_SCOPES,
    EsiAuthManager,
    EsiClient,
    EsiTemporaryError,
    access_token_claims,
)


def make_token(client_id: str, character_id: int = 2116662655) -> str:
    def encode(value: dict) -> str:
        return base64.urlsafe_b64encode(
            json.dumps(value).encode("utf-8")
        ).decode("ascii").rstrip("=")

    return ".".join([
        encode({"alg": "RS256", "typ": "JWT"}),
        encode({
            "iss": "https://login.eveonline.com/",
            "aud": [client_id, "EVE Online"],
            "exp": time.time() + 1200,
            "sub": f"CHARACTER:EVE:{character_id}",
            "name": "Plunder Test",
            "scp": list(ESI_SCOPES),
        }),
        "signature",
    ])


class FakeResponse:
    def __init__(
        self,
        payload=None,
        status_code: int = 200,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.payload = payload
        self.status_code = status_code
        self.headers = headers or {}

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(self.status_code)

    def json(self):
        return self.payload


def test_access_token_claims_validate_character_and_scopes() -> None:
    claims = access_token_claims(make_token("client-id"), "client-id")
    assert claims["name"] == "Plunder Test"
    assert claims["sub"] == "CHARACTER:EVE:2116662655"


def test_location_and_set_destination_use_selected_character(monkeypatch) -> None:
    token = make_token("client-id")
    record = {
        "character_id": 2116662655,
        "name": "Plunder Test",
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEA-tests")
    client.remember_access_token(record)
    calls: list[tuple[str, dict]] = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse({"solar_system_id": 30000001})

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse(None, 204)

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    monkeypatch.setattr("app.esi.requests.post", fake_post)

    assert client.character_location(record, "client-id") == 30000001
    client.set_destination(record, "client-id", 30000003, clear_other_waypoints=True)
    assert "/characters/2116662655/location" in calls[0][0]
    assert calls[1][1]["params"]["destination_id"] == 30000003
    assert calls[1][1]["params"]["clear_other_waypoints"] == "true"

    client.set_destinations(
        record,
        "client-id",
        [30000004, 30000005],
        clear_other_waypoints=True,
    )
    assert calls[2][1]["params"]["destination_id"] == 30000004
    assert calls[2][1]["params"]["clear_other_waypoints"] == "true"
    assert calls[3][1]["params"]["destination_id"] == 30000005
    assert calls[3][1]["params"]["clear_other_waypoints"] == "false"


def test_market_average_price_is_cached(monkeypatch) -> None:
    calls = 0

    def fake_get(_url, **_kwargs):
        nonlocal calls
        calls += 1
        return FakeResponse([
            {"type_id": 16274, "average_price": 707.59},
            {"type_id": 17889, "adjusted_price": 500.0},
        ])

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    client = EsiClient("PEA-tests")
    assert client.market_average_price(16274) == 707.59
    assert client.market_average_price(16274) == 707.59
    assert client.market_average_price(17889) is None
    assert calls == 1


def test_login_ignores_unrelated_local_request_before_callback(monkeypatch) -> None:
    client_id = "client-id"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as temporary_socket:
        temporary_socket.bind(("127.0.0.1", 0))
        port = temporary_socket.getsockname()[1]

    token_response_received = threading.Event()

    def fake_post(_url, **_kwargs):
        token_response_received.set()
        return FakeResponse({
            "access_token": make_token(client_id),
            "refresh_token": "refresh-token",
            "expires_in": 1200,
        })

    monkeypatch.setattr("app.esi.requests.post", fake_post)
    manager = EsiAuthManager()
    redirect_uri = f"http://localhost:{port}/callback/"
    authorization_url = manager.begin_login(client_id, redirect_uri)
    state = parse_qs(urlparse(authorization_url).query)["state"][0]

    with urlopen(f"http://localhost:{port}/favicon.ico", timeout=2) as response:
        assert response.status == 204
    assert manager._server is not None

    with urlopen(
        f"http://localhost:{port}/callback/?code=authorization-code&state={state}",
        timeout=2,
    ) as response:
        assert response.status == 200
    assert token_response_received.wait(2)

    deadline = time.monotonic() + 2
    while manager._server is not None and time.monotonic() < deadline:
        time.sleep(0.01)
    assert manager._server is None


def test_mail_send_and_read_use_selected_characters(monkeypatch) -> None:
    token = make_token("client-id")
    sender = {
        "character_id": 1001,
        "name": "Sender",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    receiver = {
        "character_id": 2002,
        "name": "Receiver",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEA-tests")
    client.remember_access_token(sender)
    client.remember_access_token(receiver)
    calls: list[tuple[str, dict]] = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse(987654, 201)

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("/mail/"):
            return FakeResponse([{
                "mail_id": 44,
                "from": 1001,
                "subject": "[PEA SYNC v1] abc 1/1",
                "timestamp": "2026-08-01T12:00:00Z",
            }])
        return FakeResponse({
            "mail_id": 44,
            "from": 1001,
            "subject": "[PEA SYNC v1] abc 1/1",
            "timestamp": "2026-08-01T12:00:00Z",
            "body": "PEA_SYNC_V1|abc|1|1|" + "0" * 64 + "\ndata",
        })

    monkeypatch.setattr("app.esi.requests.post", fake_post)
    monkeypatch.setattr("app.esi.requests.get", fake_get)

    assert client.send_mail(sender, "client-id", 2002, "subject", "body") == 987654
    sent = calls[0][1]["json"]
    assert sent["recipients"] == [{"recipient_id": 2002, "recipient_type": "character"}]
    assert sent["approved_cost"] == 0

    assert client.mail_headers(receiver, "client-id", maximum=10)[0]["mail_id"] == 44
    assert client.mail_detail(receiver, "client-id", 44)["from"] == 1001


def test_mail_detail_retries_temporary_timeout(monkeypatch) -> None:
    token = make_token("client-id")
    receiver = {
        "character_id": 2002,
        "name": "Receiver",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEA-tests")
    client.remember_access_token(receiver)
    calls = 0
    sleeps: list[float] = []

    def fake_get(_url, **kwargs):
        nonlocal calls
        calls += 1
        assert kwargs["timeout"] == (15, 45)
        if calls < 3:
            raise requests.ReadTimeout("temporary ESI delay")
        return FakeResponse({"mail_id": 44, "from": 1001, "body": "data"})

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    monkeypatch.setattr("app.esi.time.sleep", sleeps.append)

    assert client.mail_detail(receiver, "client-id", 44)["mail_id"] == 44
    assert calls == 3
    assert sleeps == [1.5, 3.0]


def test_mail_detail_reports_temporary_failure_after_retries(monkeypatch) -> None:
    token = make_token("client-id")
    receiver = {
        "character_id": 2002,
        "name": "Receiver",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEA-tests")
    client.remember_access_token(receiver)
    calls = 0

    def fake_get(_url, **_kwargs):
        nonlocal calls
        calls += 1
        raise requests.ReadTimeout("temporary ESI delay")

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    monkeypatch.setattr("app.esi.time.sleep", lambda _seconds: None)

    with pytest.raises(EsiTemporaryError):
        client.mail_detail(receiver, "client-id", 44)
    assert calls == 3


def test_mail_headers_retries_retryable_http_status(monkeypatch) -> None:
    token = make_token("client-id")
    receiver = {
        "character_id": 2002,
        "name": "Receiver",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEA-tests")
    client.remember_access_token(receiver)
    responses = [
        FakeResponse(None, 503, {"Retry-After": "2"}),
        FakeResponse([{
            "mail_id": 44,
            "from": 1001,
            "subject": "[PEA SYNC v1] abc 1/1",
            "timestamp": "2026-08-01T12:00:00Z",
        }]),
    ]
    sleeps: list[float] = []

    monkeypatch.setattr("app.esi.requests.get", lambda _url, **_kwargs: responses.pop(0))
    monkeypatch.setattr("app.esi.time.sleep", sleeps.append)

    headers = client.mail_headers(receiver, "client-id", maximum=10)
    assert headers[0]["mail_id"] == 44
    assert sleeps == [2.0]


def test_contact_endpoints_follow_pagination_and_scopes(monkeypatch) -> None:
    from app.esi_settings import CONTACT_ESI_SCOPES

    token = make_token("client-id")
    record = {
        "character_id": 2116662655,
        "name": "Plunder Test",
        "scopes": list(CONTACT_ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEARL-tests")
    client.remember_access_token(record)
    pages: list[int] = []

    def fake_get(url, **kwargs):
        pages.append(int(kwargs["params"]["page"]))
        page = pages[-1]
        return FakeResponse(
            [{"contact_id": page, "contact_type": "character", "standing": 5.0}],
            headers={"X-Pages": "2"},
        )

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    contacts = client.character_contacts(record, "client-id")
    assert [item["contact_id"] for item in contacts] == [1, 2]
    assert pages == [1, 2]


def test_resolve_character_id_uses_public_universe_ids(monkeypatch) -> None:
    calls: list[tuple[str, dict]] = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse({
            "characters": [{"id": 2116662655, "name": "Plunder Skol"}]
        })

    monkeypatch.setattr("app.esi.requests.post", fake_post)
    client = EsiClient("PEARL-tests")
    assert client.resolve_character_id("Plunder Skol") == 2116662655
    assert calls[0][1]["json"] == ["Plunder Skol"]
    assert calls[0][1]["params"]["datasource"] == "tranquility"


def test_character_record_accepts_partial_optional_scope_grant() -> None:
    token = make_token("client-id")
    parts = token.split(".")
    claims = json.loads(base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4)))
    claims["scp"] = ["esi-location.read_location.v1", "esi-ui.write_waypoint.v1"]
    encoded = base64.urlsafe_b64encode(json.dumps(claims).encode("utf-8")).decode("ascii").rstrip("=")
    partial_token = ".".join([parts[0], encoded, parts[2]])
    from app.esi import character_record_from_token

    record = character_record_from_token(
        {"access_token": partial_token, "refresh_token": "refresh"},
        "client-id",
    )
    assert record["character_id"] == 2116662655
    assert record["scopes"] == [
        "esi-location.read_location.v1",
        "esi-ui.write_waypoint.v1",
    ]


def test_fleet_read_and_name_resolution_use_logged_character(monkeypatch) -> None:
    token = make_token("client-id")
    record = {
        "character_id": 2116662655,
        "name": "Plunder Test",
        "scopes": list(ESI_SCOPES),
        "_access_token": token,
        "_access_expires_at": time.time() + 1200,
    }
    client = EsiClient("PEARL-tests")
    client.remember_access_token(record)
    calls: list[tuple[str, dict]] = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        if url.endswith("/fleet/"):
            return FakeResponse({"fleet_id": 987, "role": "fleet_commander"})
        if url.endswith("/fleets/987/members/"):
            return FakeResponse([
                {"character_id": 10, "solar_system_id": 30000001},
                {"character_id": 20, "solar_system_id": 30000002},
            ])
        raise AssertionError(url)

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        assert url.endswith("/universe/names/")
        return FakeResponse([
            {"id": 10, "name": "Pilot One", "category": "character"},
            {"id": 20, "name": "Pilot Two", "category": "character"},
        ])

    monkeypatch.setattr("app.esi.requests.get", fake_get)
    monkeypatch.setattr("app.esi.requests.post", fake_post)

    fleet = client.character_fleet(record, "client-id")
    assert fleet["fleet_id"] == 987
    members = client.fleet_members(record, "client-id", 987)
    assert [item["character_id"] for item in members] == [10, 20]
    assert client.resolve_names([10, 20]) == {10: "Pilot One", 20: "Pilot Two"}
