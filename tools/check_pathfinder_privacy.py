from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def fail(message: str) -> int:
    print(f"Pathfinder privacy audit: FALHOU, {message}")
    return 1


def main() -> int:
    widget = read("app/pathfinder_widget.py")
    helper = read("app/pathfinder_webview.py")
    config = read("app/config.py")

    combined = widget + "\n" + helper
    forbidden_runtime_tokens = (
        "CookieManager",
        "GetCookiesAsync",
        ".cookies(",
        ".cookies_for_url(",
        ".set_cookie(",
        ".delete_cookie(",
        "PasswordVault",
        "password_value",
    )
    for token in forbidden_runtime_tokens:
        if token in combined:
            return fail(f"API proibida encontrada: {token}")

    forbidden_config_keys = (
        "pathfinder_password",
        "pathfinder_cookie",
        "pathfinder_token",
        "pathfinder_auth",
        "pathfinder_oauth",
    )
    for token in forbidden_config_keys:
        if token in config:
            return fail(f"chave de autenticacao proibida encontrada no config: {token}")

    if "def safe_browser_route" not in helper:
        return fail("sanitizador de rota do navegador ausente")
    if 'urlunsplit((scheme, netloc, parsed.path or "/", "", ""))' not in helper:
        return fail("rota sanitizada deixou de remover query/fragment")

    snapshot_start = widget.find("_PATHFINDER_SNAPSHOT_JS")
    snapshot_end = widget.find("def _webview_type", snapshot_start)
    if snapshot_start < 0 or snapshot_end < 0:
        return fail("bloco JavaScript Pathfinder nao localizado")
    snapshot = widget[snapshot_start:snapshot_end]
    if "location.href" in snapshot or '"href"' in snapshot:
        return fail("snapshot passou a capturar URL completa")

    profile_start = helper.find("def pathfinder_browser_profile_dir")
    profile_end = helper.find("def safe_browser_route", profile_start)
    if profile_start < 0 or profile_end < 0:
        return fail("helper do perfil WebView2 nao localizado")
    profile_body = helper[profile_start:profile_end]
    for token in ("mkdir(", "read_text(", "write_text(", "iterdir(", "glob(", "rmtree("):
        if token in profile_body:
            return fail(f"PEARL passou a manipular o perfil do navegador: {token}")

    poll_start = widget.find("def poll_snapshot")
    poll_end = widget.find("def _snapshot_received", poll_start)
    poll = widget[poll_start:poll_end]
    guard = poll.find("if not self._current_page_is_pathfinder_map()")
    evaluate = poll.find("evaluate_js")
    if guard < 0 or evaluate < 0 or guard > evaluate:
        return fail("JavaScript pode executar antes da verificacao /map")

    print("Pathfinder privacy audit: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
