from __future__ import annotations

"""Conservative dead-path audit for PEARL.

This is not a generic Python "delete everything with zero references" tool.
Qt callbacks, HTTP handler overrides, compatibility shims and intentionally
public/tested helpers are valid even when static call counting is zero.  The
audit therefore fails only for *new, unclassified* zero-reference definitions.
That gives PEARL a reviewable inventory instead of silently accumulating dead
methods after each release.
"""

import ast
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"

# Exact path/name pairs retained deliberately. Reasons are reported so a future
# maintainer can decide whether the compatibility/API promise may be removed.
RETAINED: dict[tuple[str, str], str] = {
    ("app/chatlogs.py", "discover_character_names"): "public/tested compatibility helper; combined discovery is preferred at runtime",
    ("app/market_logic.py", "message_marks_offer_unavailable"): "public/tested market parsing helper re-exported by main_window",
    ("app/market_logic.py", "market_reply_action"): "public/tested market parsing helper re-exported by main_window",
    ("app/ui_widgets.py", "wheelEvent"): "shared Qt event override (multiple compact widgets)",
    ("app/ui_widgets.py", "fullText"): "shared Qt completer override",
    ("app/main_window.py", "_route_cyno_waypoints"): "route compatibility helper retained for older integrations",
    ("app/main_window.py", "_escalation_send_character"): "primary-pilot compatibility alias",
    ("app/main_window.py", "map_calculate_temporary_route"): "older quick-route compatibility alias",
    ("app/main_window.py", "process_monitored_message"): "compatibility wrapper; runtime routes Intel/market through dedicated worker signals",
    ("app/main_window.py", "send_recommended_waypoints"): "older route-send compatibility alias",
    ("app/main_window.py", "send_set_destination"): "older destination-send compatibility alias",
    ("app/navigation.py", "plan_multi_stop_route"): "public/tested navigation helper",
    ("app/teamwork_ledger.py", "monthly_files"): "public/tested ledger inspection API",
    ("app/teamwork_ledger.py", "outstanding_credit_history"): "public/tested ledger inspection API",
    ("app/teamwork_ledger.py", "settle_outstanding_runs"): "public compatibility wrapper for global pooled settlement",
    ("app/chatlogs.py", "select_new_messages"): "public/tested chatlog helper",
    ("app/chatlogs.py", "parse_chat_log"): "public/tested parser helper",
    ("app/pathfinder.py", "endpoint_rows_for_system"): "public/tested Pathfinder helper",
    ("app/fuel.py", "estimate_black_ops_fuel"): "public/tested fuel helper",
    ("app/preview_tool.py", "wheelEvent"): "Qt event override (multiple subclasses)",
    ("app/preview_tool.py", "paintEvent"): "Qt paint override (multiple subclasses)",
    ("app/preview_tool.py", "_save_selected_profile"): "preview compatibility slot",
    ("app/esi.py", "market_average_price"): "public/tested ESI helper",
    ("app/esi.py", "do_GET"): "BaseHTTPRequestHandler override",
    ("app/esi.py", "log_message"): "BaseHTTPRequestHandler override",
    ("app/map_tool/widget.py", "wheelEvent"): "Qt event override (multiple subclasses)",
    ("app/map_tool/widget.py", "drawBackground"): "QGraphicsScene override",
    ("app/map_live_data.py", "handle_starttag"): "HTMLParser callback override",
    ("app/map_live_data.py", "handle_data"): "HTMLParser callback override",
    ("app/map_live_data.py", "handle_endtag"): "HTMLParser callback override",
}


def runtime_python_files() -> list[Path]:
    result: list[Path] = []
    for path in ROOT.rglob("*.py"):
        if any(part in {"tests", ".venv", "venv", "build", "dist", "__pycache__"} for part in path.parts):
            continue
        if path.name.startswith("translations"):
            continue
        result.append(path)
    return result


def loaded_names() -> Counter[str]:
    uses: Counter[str] = Counter()
    for path in runtime_python_files():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                uses[node.id] += 1
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                uses[node.attr] += 1
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in {"getattr", "hasattr", "setattr"}
                and len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                uses[node.args[1].value] += 1
    return uses


def unreferenced_definitions() -> list[tuple[str, str, int]]:
    uses = loaded_names()
    candidates: list[tuple[str, str, int]] = []
    for path in sorted(APP.rglob("*.py")):
        if path.name.startswith("translations"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = path.relative_to(ROOT).as_posix()
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if node.name.startswith("__") or uses[node.name] > 0:
                continue
            candidates.append((rel, node.name, node.lineno))
    return sorted(candidates)


def main() -> int:
    candidates = unreferenced_definitions()
    unknown = [item for item in candidates if (item[0], item[1]) not in RETAINED]
    stale_allowlist = [pair for pair in RETAINED if not any((p, n) == pair for p, n, _line in candidates)]

    print("PEARL source-path audit")
    print("zero-reference definitions:", len(candidates))
    for path, name, line in candidates:
        reason = RETAINED.get((path, name), "UNCLASSIFIED")
        print(f" - {path}:{line} {name}: {reason}")

    if unknown:
        print("SOURCE-PATH AUDIT: FAILED")
        print("Unclassified possible dead code:")
        for item in unknown:
            print(" -", item)
        return 1
    if stale_allowlist:
        print("SOURCE-PATH AUDIT: FAILED")
        print("Stale retained entries (definition/reference status changed):")
        for item in stale_allowlist:
            print(" -", item)
        return 1

    print("SOURCE-PATH AUDIT: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
