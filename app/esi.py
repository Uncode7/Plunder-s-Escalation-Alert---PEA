from __future__ import annotations

import base64
import hashlib
import json
import logging
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable, Iterable
from urllib.parse import parse_qs, urlencode, urlparse

import requests
from PySide6.QtCore import QObject, Signal

from .esi_settings import (
    BLUEPRINT_ESI_SCOPE,
    INDUSTRY_JOBS_ESI_SCOPE,
    CONTACT_ESI_SCOPES,
    DEFAULT_ESI_CLIENT_ID,
    DEFAULT_REDIRECT_URI,
    ESI_SCOPES,
    OPTIONAL_STRUCTURE_INFO_SCOPE,
    OPTIONAL_STRUCTURE_SEARCH_SCOPE,
    SKILL_ESI_SCOPE,
)
from .secure_store import protect_secret, unprotect_secret

SSO_AUTHORIZE_URL = "https://login.eveonline.com/v2/oauth/authorize"
SSO_TOKEN_URL = "https://login.eveonline.com/v2/oauth/token"
ESI_BASE_URL = "https://esi.evetech.net"
ESI_COMPATIBILITY_DATE = "2026-08-03"
ESI_CONNECT_TIMEOUT_SECONDS = 15
ESI_MAIL_READ_TIMEOUT_SECONDS = 45
ESI_MAIL_GET_ATTEMPTS = 3
ESI_RETRYABLE_STATUS_CODES = frozenset({420, 429, 500, 502, 503, 504, 520})
ESI_MAX_RETRY_DELAY_SECONDS = 60.0


class EsiTemporaryError(RuntimeError):
    """Raised when a safe ESI read operation repeatedly fails temporarily."""



class _DualStackCallbackServer(ThreadingHTTPServer):
    """Accept localhost callbacks over IPv4 and IPv6 when Windows permits it."""

    address_family = socket.AF_INET6
    allow_reuse_address = True
    daemon_threads = True

    def server_bind(self) -> None:
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


def _callback_server(
    hostname: str,
    port: int,
    handler: type[BaseHTTPRequestHandler],
) -> ThreadingHTTPServer:
    if hostname == "localhost":
        try:
            return _DualStackCallbackServer(("::", port), handler)
        except OSError:
            # IPv6 can be disabled by Windows or local security software.
            return ThreadingHTTPServer(("127.0.0.1", port), handler)
    return ThreadingHTTPServer((hostname, port), handler)


def _base64url_decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def access_token_claims(
    access_token: str,
    client_id: str,
    required_scopes: Iterable[str] = ESI_SCOPES,
) -> dict[str, object]:
    parts = access_token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid EVE SSO access token")
    claims = json.loads(_base64url_decode(parts[1]).decode("utf-8"))
    if not isinstance(claims, dict):
        raise ValueError("Invalid EVE SSO token claims")
    issuer = str(claims.get("iss", ""))
    if issuer not in {
        "https://login.eveonline.com",
        "https://login.eveonline.com/",
        "login.eveonline.com",
        "logineveonline.com",
    }:
        raise ValueError("Unexpected EVE SSO token issuer")
    audience = claims.get("aud", [])
    audiences = [audience] if isinstance(audience, str) else list(audience)
    if client_id not in audiences or "EVE Online" not in audiences:
        raise ValueError("EVE SSO token audience does not match this application")
    if float(claims.get("exp", 0) or 0) <= time.time():
        raise ValueError("EVE SSO access token is expired")
    scopes = claims.get("scp", [])
    granted = {str(scopes)} if isinstance(scopes, str) else {str(item) for item in scopes}
    missing = set(required_scopes) - granted
    if missing:
        raise ValueError("EVE SSO did not grant every required permission")
    return claims


def character_record_from_token(payload: dict[str, object], client_id: str) -> dict[str, object]:
    access_token = str(payload.get("access_token", ""))
    refresh_token = str(payload.get("refresh_token", ""))
    claims = access_token_claims(access_token, client_id, ())
    subject = str(claims.get("sub", ""))
    try:
        character_id = int(subject.rsplit(":", 1)[-1])
    except (TypeError, ValueError) as exc:
        raise ValueError("EVE SSO token has no valid character ID") from exc
    return {
        "character_id": character_id,
        "name": str(claims.get("name", f"Character {character_id}")),
        "refresh_token": protect_secret(refresh_token),
        "scopes": sorted(
            {str(item) for item in claims.get("scp", [])}
            if not isinstance(claims.get("scp", []), str)
            else {str(claims.get("scp", ""))}
        ),
        "jdc_level": 5,
        "current_system_id": None,
        "current_system_name": "",
    }


class EsiAuthManager(QObject):
    login_succeeded = Signal(object)
    login_failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._server: ThreadingHTTPServer | None = None

    def begin_login(
        self,
        client_id: str,
        redirect_uri: str,
        requested_scopes: Iterable[str] | None = None,
    ) -> str:
        if self._server is not None:
            raise RuntimeError("An EVE SSO login is already in progress")
        client_id = client_id.strip() or DEFAULT_ESI_CLIENT_ID
        parsed = urlparse(redirect_uri)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"localhost", "127.0.0.1"}
            or not parsed.port
        ):
            raise ValueError("The callback must be a local HTTP address with an explicit port")

        verifier = base64.urlsafe_b64encode(secrets.token_bytes(48)).decode().rstrip("=")
        challenge = base64.urlsafe_b64encode(
            hashlib.sha256(verifier.encode("ascii")).digest()
        ).decode().rstrip("=")
        state = secrets.token_urlsafe(24)
        callback: dict[str, str] = {}
        callback_received = threading.Event()
        expected_path = parsed.path or "/"
        accepted_paths = {expected_path}
        if expected_path != "/":
            accepted_paths.add(expected_path.rstrip("/"))

        class CallbackHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                request = urlparse(self.path)
                if request.path not in accepted_paths:
                    # Browsers and security tools may probe favicon.ico or the
                    # port before the real OAuth callback. Do not consume the
                    # pending login when that happens.
                    self.send_response(204)
                    self.end_headers()
                    return
                query = parse_qs(request.query)
                callback["code"] = str(query.get("code", [""])[0])
                callback["state"] = str(query.get("state", [""])[0])
                callback["error"] = str(query.get("error_description", query.get("error", [""]))[0])
                callback_received.set()
                body = (
                    "<html><body style='font-family:sans-serif;background:#101713;color:#e7eee9;"
                    "padding:40px'><h2>PEARL</h2><p>Authorization received. "
                    "You can return to the application.</p></body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, _format: str, *_args: object) -> None:
                return

        server = _callback_server(parsed.hostname, parsed.port, CallbackHandler)
        server.timeout = 0.5
        self._server = server
        scopes = tuple(dict.fromkeys(requested_scopes or ESI_SCOPES))
        thread = threading.Thread(
            target=self._complete_login,
            args=(
                server,
                callback,
                callback_received,
                client_id,
                redirect_uri,
                verifier,
                state,
                scopes,
            ),
            daemon=True,
        )
        thread.start()
        return SSO_AUTHORIZE_URL + "?" + urlencode({
            "response_type": "code",
            "redirect_uri": redirect_uri,
            "client_id": client_id,
            "scope": " ".join(scopes),
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        })

    def _complete_login(
        self,
        server: ThreadingHTTPServer,
        callback: dict[str, str],
        callback_received: threading.Event,
        client_id: str,
        redirect_uri: str,
        verifier: str,
        expected_state: str,
        requested_scopes: Iterable[str],
    ) -> None:
        try:
            deadline = time.monotonic() + 180
            while not callback_received.is_set() and time.monotonic() < deadline:
                server.handle_request()
            if callback.get("error"):
                raise RuntimeError(callback["error"])
            if not callback.get("code"):
                raise TimeoutError(
                    "No EVE SSO callback was received. Confirm that the registered "
                    f"callback is exactly {redirect_uri} and try again."
                )
            if not secrets.compare_digest(callback.get("state", ""), expected_state):
                raise RuntimeError("EVE SSO state validation failed")
            response = requests.post(
                SSO_TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "code": callback["code"],
                    "client_id": client_id,
                    "code_verifier": verifier,
                    "redirect_uri": redirect_uri,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=(15, 30),
            )
            response.raise_for_status()
            payload = response.json()
            record = character_record_from_token(payload, client_id)
            granted = set(str(item) for item in record.get("scopes", []))
            missing = set(requested_scopes) - granted
            if missing:
                raise ValueError("EVE SSO did not grant every requested permission")
            record["_access_token"] = str(payload.get("access_token", ""))
            record["_access_expires_at"] = time.time() + int(payload.get("expires_in", 1200))
            self.login_succeeded.emit(record)
        except Exception as exc:  # noqa: BLE001
            logging.exception("EVE SSO login failed")
            self.login_failed.emit(str(exc))
        finally:
            server.server_close()
            self._server = None


class EsiClient:
    def __init__(
        self,
        user_agent: str,
        record_updated: Callable[[dict[str, object]], None] | None = None,
    ) -> None:
        self.user_agent = user_agent
        self.record_updated = record_updated
        self._access: dict[int, tuple[str, float, frozenset[str]]] = {}
        self._access_lock = threading.RLock()
        # Structure discovery can be triggered by map refresh, route planning
        # and background cache warming. Keep those HTTP calls serialized even
        # when future callers bypass MainWindow's background task group.
        self._structure_lock = threading.RLock()
        self._market_prices: dict[int, float] = {}
        self._market_adjusted_prices: dict[int, float] = {}
        self._market_prices_expires_at = 0.0
        self._industry_cost_indices: dict[int, dict[str, float]] = {}
        self._industry_cost_indices_expires_at = 0.0
        self._public_character_cache: dict[int, dict[str, object]] = {}
        self._public_corporation_cache: dict[int, dict[str, object]] = {}
        self._resolved_alliance_ids: dict[str, int] = {}

    @property
    def headers(self) -> dict[str, str]:
        return {
            "User-Agent": self.user_agent,
            "X-Compatibility-Date": ESI_COMPATIBILITY_DATE,
        }

    @staticmethod
    def _retry_delay(response: requests.Response | None, attempt: int) -> float:
        if response is not None:
            for header_name in ("Retry-After", "X-ESI-Error-Limit-Reset"):
                raw_value = response.headers.get(header_name)
                if raw_value is None:
                    continue
                try:
                    return min(
                        ESI_MAX_RETRY_DELAY_SECONDS,
                        max(1.0, float(raw_value)),
                    )
                except (TypeError, ValueError):
                    continue
        return min(
            ESI_MAX_RETRY_DELAY_SECONDS,
            1.5 * (2 ** max(0, int(attempt))),
        )

    def _mail_get(
        self,
        url: str,
        *,
        headers: dict[str, str],
        params: dict[str, object] | None = None,
    ) -> requests.Response:
        """GET an EVE Mail resource with retries safe for idempotent reads."""
        last_error: BaseException | None = None
        for attempt in range(ESI_MAIL_GET_ATTEMPTS):
            response: requests.Response | None = None
            try:
                response = requests.get(
                    url,
                    headers=headers,
                    params=params,
                    timeout=(
                        ESI_CONNECT_TIMEOUT_SECONDS,
                        ESI_MAIL_READ_TIMEOUT_SECONDS,
                    ),
                )
                if response.status_code not in ESI_RETRYABLE_STATUS_CODES:
                    response.raise_for_status()
                    return response
                last_error = requests.HTTPError(
                    f"EVE ESI temporarily returned HTTP {response.status_code}",
                    response=response,
                )
            except (requests.Timeout, requests.ConnectionError) as error:
                last_error = error

            if attempt + 1 >= ESI_MAIL_GET_ATTEMPTS:
                break
            time.sleep(self._retry_delay(response, attempt))

        raise EsiTemporaryError(
            "EVE ESI did not answer the mail request after repeated attempts."
        ) from last_error

    def remember_access_token(self, record: dict[str, object]) -> None:
        token = str(record.pop("_access_token", ""))
        expires = float(record.pop("_access_expires_at", 0) or 0)
        if token and expires:
            scopes = frozenset(str(item) for item in record.get("scopes", []) if str(item))
            if not scopes:
                scopes = frozenset(ESI_SCOPES)
            self._access[int(record["character_id"])] = (token, expires, scopes)

    @staticmethod
    def record_has_scopes(
        record: dict[str, object],
        required_scopes: Iterable[str],
    ) -> bool:
        granted = {str(item) for item in record.get("scopes", []) if str(item)}
        return set(required_scopes).issubset(granted)

    def _access_token(
        self,
        record: dict[str, object],
        client_id: str,
        required_scopes: Iterable[str] = (),
    ) -> str:
        with self._access_lock:
            character_id = int(record.get("character_id", 0))
            required = frozenset(str(scope) for scope in required_scopes)
            cached = self._access.get(character_id)
            if cached and cached[1] > time.time() + 60 and required.issubset(cached[2]):
                return cached[0]
            refresh_token = unprotect_secret(str(record.get("refresh_token", "")))
            response = requests.post(
                SSO_TOKEN_URL,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": client_id,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=(15, 30),
            )
            response.raise_for_status()
            payload = response.json()
            access_token = str(payload.get("access_token", ""))
            claims = access_token_claims(access_token, client_id, required)
            raw_scopes = claims.get("scp", [])
            granted = (
                {str(raw_scopes)}
                if isinstance(raw_scopes, str)
                else {str(item) for item in raw_scopes}
            )
            record["scopes"] = sorted(granted)
            expires_at = time.time() + int(payload.get("expires_in", 1200))
            self._access[character_id] = (access_token, expires_at, frozenset(granted))
            rotated_refresh = str(payload.get("refresh_token", ""))
            if rotated_refresh:
                record["refresh_token"] = protect_secret(rotated_refresh)
            if self.record_updated:
                self.record_updated(record)
            return access_token

    def character_fleet(self, record: dict[str, object], client_id: str) -> dict[str, object]:
        token = self._access_token(
            record, client_id, ("esi-fleets.read_fleet.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        character_id = int(record["character_id"])
        response = requests.get(
            f"{ESI_BASE_URL}/characters/{character_id}/fleet/",
            headers=headers,
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("EVE ESI returned invalid fleet data")
        return dict(payload)

    def fleet_members(
        self,
        record: dict[str, object],
        client_id: str,
        fleet_id: int,
    ) -> list[dict[str, object]]:
        token = self._access_token(
            record, client_id, ("esi-fleets.read_fleet.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        response = requests.get(
            f"{ESI_BASE_URL}/fleets/{int(fleet_id)}/members/",
            headers=headers,
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list):
            raise ValueError("EVE ESI returned invalid fleet member data")
        return [dict(item) for item in payload if isinstance(item, dict)]

    def resolve_names(self, ids: Iterable[int]) -> dict[int, str]:
        values = []
        for value in ids:
            try:
                item_id = int(value)
            except (TypeError, ValueError):
                continue
            if item_id > 0 and item_id not in values:
                values.append(item_id)
        if not values:
            return {}
        response = requests.post(
            f"{ESI_BASE_URL}/universe/names/",
            headers=self.headers,
            params={"datasource": "tranquility"},
            json=values[:1000],
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, list):
            return {}
        result: dict[int, str] = {}
        for item in payload:
            if not isinstance(item, dict):
                continue
            try:
                item_id = int(item.get("id", 0) or 0)
            except (TypeError, ValueError):
                continue
            name = str(item.get("name", "") or "").strip()
            if item_id > 0 and name:
                result[item_id] = name
        return result

    def universe_station_info(self, station_id: int) -> dict[str, object]:
        """Read public NPC-station metadata."""
        station_id = int(station_id)
        if station_id <= 0:
            return {}
        response = requests.get(
            f"{ESI_BASE_URL}/universe/stations/{station_id}/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        return dict(payload) if isinstance(payload, dict) else {}

    def universe_system_info(self, solar_system_id: int) -> dict[str, object]:
        """Read public solar-system metadata, including security status."""
        solar_system_id = int(solar_system_id)
        if solar_system_id <= 0:
            return {}
        response = requests.get(
            f"{ESI_BASE_URL}/universe/systems/{solar_system_id}/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        return dict(payload) if isinstance(payload, dict) else {}

    def character_location(self, record: dict[str, object], client_id: str) -> int:
        token = self._access_token(
            record, client_id, ("esi-location.read_location.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        character_id = int(record["character_id"])
        response = requests.get(
            f"{ESI_BASE_URL}/characters/{character_id}/location",
            headers=headers,
            timeout=(15, 30),
        )
        response.raise_for_status()
        return int(response.json()["solar_system_id"])

    def _authenticated_paged_list(
        self,
        record: dict[str, object],
        client_id: str,
        path: str,
        required_scope: str,
        extra_params: dict[str, object] | None = None,
    ) -> list[dict[str, object]]:
        """Read one authenticated paginated ESI list with bounded requests.

        Contact endpoints are cached by ESI, but can span multiple pages for
        large corporations or alliances.  The X-Pages header is honored while
        keeping a hard upper bound so a malformed response cannot create an
        unbounded request loop.
        """
        token = self._access_token(record, client_id, (required_scope,))
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        values: list[dict[str, object]] = []
        page = 1
        total_pages = 1
        while page <= min(total_pages, 100):
            params: dict[str, object] = {"datasource": "tranquility", "page": page}
            if extra_params:
                params.update(extra_params)
            response = requests.get(
                f"{ESI_BASE_URL}{path}",
                params=params,
                headers=headers,
                timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
            )
            response.raise_for_status()
            payload = response.json()
            if isinstance(payload, list):
                values.extend(dict(item) for item in payload if isinstance(item, dict))
            try:
                total_pages = max(1, int(response.headers.get("X-Pages", "1") or 1))
            except (TypeError, ValueError):
                total_pages = 1
            page += 1
        return values


    def character_assets(
        self,
        record: dict[str, object],
        client_id: str,
    ) -> list[dict[str, object]]:
        character_id = int(record.get("character_id", 0) or 0)
        if character_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/characters/{character_id}/assets/",
            "esi-assets.read_assets.v1",
        )

    def character_skills(
        self,
        record: dict[str, object],
        client_id: str,
    ) -> dict[int, int]:
        character_id = int(record.get("character_id", 0) or 0)
        if character_id <= 0:
            return {}
        token = self._access_token(record, client_id, (SKILL_ESI_SCOPE,))
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        response = requests.get(
            f"{ESI_BASE_URL}/characters/{character_id}/skills/",
            params={"datasource": "tranquility"},
            headers=headers,
            timeout=(ESI_CONNECT_TIMEOUT_SECONDS, 30),
        )
        response.raise_for_status()
        payload = response.json()
        skills = payload.get("skills", []) if isinstance(payload, dict) else []
        result: dict[int, int] = {}
        if isinstance(skills, list):
            for item in skills:
                if not isinstance(item, dict):
                    continue
                try:
                    skill_id = int(item.get("skill_id", 0) or 0)
                    level = int(item.get("trained_skill_level", 0) or 0)
                except (TypeError, ValueError):
                    continue
                if skill_id > 0:
                    result[skill_id] = max(0, min(5, level))
        return result

    def character_blueprints(
        self,
        record: dict[str, object],
        client_id: str,
    ) -> list[dict[str, object]]:
        character_id = int(record.get("character_id", 0) or 0)
        if character_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/characters/{character_id}/blueprints/",
            BLUEPRINT_ESI_SCOPE,
        )

    def character_industry_jobs(
        self,
        record: dict[str, object],
        client_id: str,
        *,
        include_completed: bool = False,
    ) -> list[dict[str, object]]:
        character_id = int(record.get("character_id", 0) or 0)
        if character_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/characters/{character_id}/industry/jobs/",
            INDUSTRY_JOBS_ESI_SCOPE,
            {"include_completed": "true" if include_completed else "false"},
        )

    def character_contacts(
        self,
        record: dict[str, object],
        client_id: str,
    ) -> list[dict[str, object]]:
        character_id = int(record.get("character_id", 0) or 0)
        if character_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/characters/{character_id}/contacts/",
            CONTACT_ESI_SCOPES[0],
        )

    def corporation_contacts(
        self,
        record: dict[str, object],
        client_id: str,
        corporation_id: int,
    ) -> list[dict[str, object]]:
        corporation_id = int(corporation_id)
        if corporation_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/corporations/{corporation_id}/contacts/",
            CONTACT_ESI_SCOPES[1],
        )

    def alliance_contacts(
        self,
        record: dict[str, object],
        client_id: str,
        alliance_id: int,
    ) -> list[dict[str, object]]:
        alliance_id = int(alliance_id)
        if alliance_id <= 0:
            return []
        return self._authenticated_paged_list(
            record,
            client_id,
            f"/alliances/{alliance_id}/contacts/",
            CONTACT_ESI_SCOPES[2],
        )

    def _refresh_public_market_prices(self) -> None:
        if time.time() < self._market_prices_expires_at:
            return
        response = requests.get(
            f"{ESI_BASE_URL}/markets/prices/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        averages: dict[int, float] = {}
        adjusted: dict[int, float] = {}
        if isinstance(payload, list):
            for item in payload:
                if not isinstance(item, dict):
                    continue
                try:
                    type_id = int(item.get("type_id", 0) or 0)
                except (TypeError, ValueError):
                    continue
                if type_id <= 0:
                    continue
                try:
                    if item.get("average_price") is not None:
                        averages[type_id] = float(item["average_price"])
                except (TypeError, ValueError):
                    pass
                try:
                    if item.get("adjusted_price") is not None:
                        adjusted[type_id] = float(item["adjusted_price"])
                except (TypeError, ValueError):
                    pass
        self._market_prices = averages
        self._market_adjusted_prices = adjusted
        self._market_prices_expires_at = time.time() + 600

    def market_average_price(self, type_id: int) -> float | None:
        """Return ESI's public average price, cached locally for ten minutes."""
        self._refresh_public_market_prices()
        return self._market_prices.get(int(type_id))

    def market_adjusted_prices(self) -> dict[int, float]:
        """Return CCP adjusted prices used by industry Estimated Item Value."""
        self._refresh_public_market_prices()
        return dict(self._market_adjusted_prices)

    def industry_system_cost_indices(self) -> dict[int, dict[str, float]]:
        """Return public per-system industry cost indices, cached for ten minutes."""
        if time.time() < self._industry_cost_indices_expires_at:
            return {system_id: dict(values) for system_id, values in self._industry_cost_indices.items()}
        response = requests.get(
            f"{ESI_BASE_URL}/industry/systems/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        result: dict[int, dict[str, float]] = {}
        if isinstance(payload, list):
            for item in payload:
                if not isinstance(item, dict):
                    continue
                try:
                    system_id = int(item.get("solar_system_id", 0) or 0)
                except (TypeError, ValueError):
                    continue
                if system_id <= 0:
                    continue
                values: dict[str, float] = {}
                raw_indices = item.get("cost_indices", [])
                if isinstance(raw_indices, list):
                    for entry in raw_indices:
                        if not isinstance(entry, dict):
                            continue
                        activity = str(entry.get("activity") or "").casefold()
                        try:
                            cost_index = max(0.0, float(entry.get("cost_index", 0.0) or 0.0))
                        except (TypeError, ValueError):
                            continue
                        if activity:
                            values[activity] = cost_index
                result[system_id] = values
        self._industry_cost_indices = result
        self._industry_cost_indices_expires_at = time.time() + 600
        return {system_id: dict(values) for system_id, values in result.items()}

    def set_destination(
        self,
        record: dict[str, object],
        client_id: str,
        destination_id: int,
        clear_other_waypoints: bool = True,
    ) -> None:
        token = self._access_token(
            record, client_id, ("esi-ui.write_waypoint.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        response = requests.post(
            f"{ESI_BASE_URL}/ui/autopilot/waypoint",
            headers=headers,
            params={
                "add_to_beginning": "false",
                "clear_other_waypoints": str(bool(clear_other_waypoints)).lower(),
                "destination_id": int(destination_id),
            },
            timeout=(15, 30),
        )
        response.raise_for_status()

    def set_destinations(
        self,
        record: dict[str, object],
        client_id: str,
        destination_ids: list[int] | tuple[int, ...],
        clear_other_waypoints: bool = True,
    ) -> None:
        for index, destination_id in enumerate(destination_ids):
            self.set_destination(
                record,
                client_id,
                int(destination_id),
                clear_other_waypoints=clear_other_waypoints if index == 0 else False,
            )

    def search_accessible_structures(
        self,
        record: dict[str, object],
        client_id: str,
        search_text: str,
    ) -> list[int]:
        with self._structure_lock:
            token = self._access_token(record, client_id, (OPTIONAL_STRUCTURE_SEARCH_SCOPE,))
            headers = dict(self.headers)
            headers["Authorization"] = f"Bearer {token}"
            character_id = int(record["character_id"])
            response = requests.get(
                f"{ESI_BASE_URL}/characters/{character_id}/search/",
                headers=headers,
                params={
                    "categories": "structure",
                    "search": str(search_text),
                    "strict": "false",
                },
                timeout=(15, 30),
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                return []
            values = payload.get("structure", [])
            if not isinstance(values, list):
                return []
            result: list[int] = []
            for value in values:
                try:
                    structure_id = int(value)
                except (TypeError, ValueError):
                    continue
                if structure_id > 0 and structure_id not in result:
                    result.append(structure_id)
            return result

    def accessible_structure_info(
        self,
        record: dict[str, object],
        client_id: str,
        structure_id: int,
    ) -> dict[str, object]:
        with self._structure_lock:
            token = self._access_token(record, client_id, (OPTIONAL_STRUCTURE_INFO_SCOPE,))
            headers = dict(self.headers)
            headers["Authorization"] = f"Bearer {token}"
            response = requests.get(
                f"{ESI_BASE_URL}/universe/structures/{int(structure_id)}/",
                headers=headers,
                timeout=(15, 30),
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("EVE ESI returned invalid structure data")
            return dict(payload)

    def public_character_info(self, character_id: int) -> dict[str, object]:
        """Return public affiliation data for one character without ESI scopes."""
        character_id = int(character_id)
        if character_id <= 0:
            return {}
        cached = self._public_character_cache.get(character_id)
        if cached is not None:
            return dict(cached)
        response = requests.get(
            f"{ESI_BASE_URL}/characters/{character_id}/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        result = dict(payload) if isinstance(payload, dict) else {}
        self._public_character_cache[character_id] = result
        return dict(result)

    def public_corporation_info(self, corporation_id: int) -> dict[str, object]:
        """Return public corporation/alliance affiliation without ESI scopes."""
        corporation_id = int(corporation_id)
        if corporation_id <= 0:
            return {}
        cached = self._public_corporation_cache.get(corporation_id)
        if cached is not None:
            return dict(cached)
        response = requests.get(
            f"{ESI_BASE_URL}/corporations/{corporation_id}/",
            params={"datasource": "tranquility"},
            headers=self.headers,
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        result = dict(payload) if isinstance(payload, dict) else {}
        self._public_corporation_cache[corporation_id] = result
        return dict(result)

    def resolve_alliance_id(self, alliance_name: str) -> int:
        """Resolve one exact public alliance name through /universe/ids/."""
        name = str(alliance_name or "").strip()
        if not name:
            return 0
        cache_key = name.casefold()
        if cache_key in self._resolved_alliance_ids:
            return int(self._resolved_alliance_ids[cache_key])
        response = requests.post(
            f"{ESI_BASE_URL}/universe/ids/",
            headers=self.headers,
            params={"datasource": "tranquility", "language": "en"},
            json=[name],
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        alliances = payload.get("alliances", []) if isinstance(payload, dict) else []
        alliance_id = 0
        if isinstance(alliances, list):
            for item in alliances:
                if not isinstance(item, dict):
                    continue
                if str(item.get("name", "") or "").casefold() != cache_key:
                    continue
                try:
                    alliance_id = int(item.get("id", 0) or 0)
                except (TypeError, ValueError):
                    alliance_id = 0
                break
        self._resolved_alliance_ids[cache_key] = max(0, alliance_id)
        return max(0, alliance_id)

    def resolve_character_id(self, character_name: str) -> int:
        """Resolve one exact character name through ESI's public universe API."""
        name = str(character_name or "").strip()
        if not name:
            raise ValueError("Character name is empty")
        response = requests.post(
            f"{ESI_BASE_URL}/universe/ids/",
            headers=self.headers,
            params={"datasource": "tranquility", "language": "en"},
            json=[name],
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        characters = payload.get("characters", []) if isinstance(payload, dict) else []
        if not isinstance(characters, list):
            characters = []
        for item in characters:
            if not isinstance(item, dict):
                continue
            if str(item.get("name", "")).casefold() != name.casefold():
                continue
            character_id = int(item.get("id", 0) or 0)
            if character_id > 0:
                return character_id
        raise ValueError(f"Character not found: {name}")

    def resolve_mail_recipients(self, names: object) -> list[dict[str, object]]:
        """Resolve character/corporation/alliance names for an EVE Mail recipient list."""
        if isinstance(names, str):
            raw_names = [part.strip() for part in names.replace("\n", ",").split(",")]
        elif isinstance(names, (list, tuple, set)):
            raw_names = [str(value or "").strip() for value in names]
        else:
            raw_names = []
        requested = list(dict.fromkeys(name for name in raw_names if name))
        if not requested:
            return []
        response = requests.post(
            f"{ESI_BASE_URL}/universe/ids/",
            headers=self.headers,
            params={"datasource": "tranquility", "language": "en"},
            json=requested,
            timeout=(15, 30),
        )
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            return []
        supported = (("characters", "character"), ("corporations", "corporation"), ("alliances", "alliance"))
        by_name: dict[str, dict[str, object]] = {}
        for category, recipient_type in supported:
            values = payload.get(category, [])
            if not isinstance(values, list):
                continue
            for item in values:
                if not isinstance(item, dict):
                    continue
                name = str(item.get("name", "") or "").strip()
                try:
                    recipient_id = int(item.get("id", 0) or 0)
                except (TypeError, ValueError):
                    recipient_id = 0
                if name and recipient_id > 0:
                    by_name[name.casefold()] = {
                        "name": name,
                        "recipient_id": recipient_id,
                        "recipient_type": recipient_type,
                    }
        return [by_name[name.casefold()] for name in requested if name.casefold() in by_name]

    def send_mail_to_recipients(
        self,
        record: dict[str, object],
        client_id: str,
        recipients: object,
        subject: str,
        body: str,
    ) -> int:
        token = self._access_token(record, client_id, ("esi-mail.send_mail.v1",))
        normalized: list[dict[str, object]] = []
        if isinstance(recipients, list):
            seen: set[tuple[str, int]] = set()
            for item in recipients:
                if not isinstance(item, dict):
                    continue
                recipient_type = str(item.get("recipient_type", "") or "").strip().casefold()
                if recipient_type not in {"character", "corporation", "alliance", "mailing_list"}:
                    continue
                try:
                    recipient_id = int(item.get("recipient_id", 0) or 0)
                except (TypeError, ValueError):
                    recipient_id = 0
                key = (recipient_type, recipient_id)
                if recipient_id <= 0 or key in seen:
                    continue
                seen.add(key)
                normalized.append({"recipient_id": recipient_id, "recipient_type": recipient_type})
        if not normalized:
            raise ValueError("No valid EVE Mail recipients")
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        character_id = int(record["character_id"])
        response = requests.post(
            f"{ESI_BASE_URL}/characters/{character_id}/mail/",
            headers=headers,
            json={
                "approved_cost": 0,
                "body": str(body),
                "recipients": normalized,
                "subject": str(subject),
            },
            timeout=(15, 30),
        )
        response.raise_for_status()
        return int(response.json())

    def send_mail(
        self,
        record: dict[str, object],
        client_id: str,
        recipient_character_id: int,
        subject: str,
        body: str,
    ) -> int:
        """Compatibility wrapper for callers that send mail to one character."""
        return self.send_mail_to_recipients(
            record, client_id,
            [{"recipient_id": int(recipient_character_id), "recipient_type": "character"}],
            subject, body,
        )

    def mail_headers(
        self,
        record: dict[str, object],
        client_id: str,
        maximum: int = 200,
    ) -> list[dict[str, object]]:
        token = self._access_token(
            record, client_id, ("esi-mail.read_mail.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        character_id = int(record["character_id"])
        collected: list[dict[str, object]] = []
        last_mail_id: int | None = None
        while len(collected) < max(1, int(maximum)):
            params: dict[str, object] = {}
            if last_mail_id is not None:
                params["last_mail_id"] = last_mail_id
            response = self._mail_get(
                f"{ESI_BASE_URL}/characters/{character_id}/mail/",
                headers=headers,
                params=params,
            )
            page = response.json()
            if not isinstance(page, list) or not page:
                break
            valid = [dict(item) for item in page if isinstance(item, dict)]
            collected.extend(valid)
            if len(page) < 50:
                break
            ids = [int(item.get("mail_id", 0) or 0) for item in valid]
            ids = [mail_id for mail_id in ids if mail_id > 0]
            if not ids:
                break
            next_last = min(ids)
            if next_last == last_mail_id:
                break
            last_mail_id = next_last
        return collected[:maximum]

    def mail_detail(
        self,
        record: dict[str, object],
        client_id: str,
        mail_id: int,
    ) -> dict[str, object]:
        token = self._access_token(
            record, client_id, ("esi-mail.read_mail.v1",)
        )
        headers = dict(self.headers)
        headers["Authorization"] = f"Bearer {token}"
        character_id = int(record["character_id"])
        response = self._mail_get(
            f"{ESI_BASE_URL}/characters/{character_id}/mail/{int(mail_id)}/",
            headers=headers,
        )
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError("EVE ESI returned an invalid mail payload")
        return dict(payload)

