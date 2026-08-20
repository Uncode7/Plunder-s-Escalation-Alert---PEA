from __future__ import annotations

"""Static audit for PEARL user-visible text and translation coverage.

The audit is intentionally independent of PySide6 so it can run in CI and in
source-only validation environments.  It checks the complete translation
catalog, every literal translation key used by the application, known
Portuguese-leak patterns, and direct UI literals that bypass the catalog.
"""

import ast
from collections import defaultdict
from pathlib import Path
from string import Formatter
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.translations import LANGUAGE_OPTIONS, TRANSLATIONS  # noqa: E402

LANGUAGES = tuple(code for code, _label in LANGUAGE_OPTIONS)
SOURCE_ROOT = ROOT / "app"

# Text that is deliberately language-neutral: EVE vocabulary, product names,
# compact technical route tokens, symbols/units, example values and sound-preset
# names.  These are not untranslated fallbacks.
LANGUAGE_NEUTRAL_KEYS = {
    "battle_isk",
    "battle_matchup",
    "faction_angel",
    "faction_blood_raiders",
    "faction_guristas",
    "faction_sansha",
    "faction_serpentis",
    "manual_add_placeholder",
    "intel_state_intel",
    "intel_state_clear",
    "intel_filter_clear",
    "extra_placeholder",
    "fuel_jfc",
    "intel_channel_patterns_placeholder",
    "intel_clear_markers",
    "manual_entry_channel",
    "manual_type",
    "manual_value_placeholder",
    "map_ansiblex_menu",
    "map_route_gate_character",
    "minutes_suffix",
    "navigation_cyno_role",
    "navigation_jdc",
    "navigation_manual",
    "navigation_quick_escalation",
    "navigation_target",
    "navigation_target_option",
    "ok",
    "pathfinder_home",
    "pathfinder_map_label",
    "pathfinder_map_label_multiple",
    "pharolux_choice_plain",
    "preview_column_preview",
    "preview_px_suffix",
    "route_open_cyno",
    "route_step_ansiblex",
    "route_step_gate",
    "route_step_jump",
    "route_step_wormhole",
    "sound_coin_insert",
    "sound_fart",
    "sound_quick_adventure",
    "sound_stay_calm",
    "sound_twenty_minutes",
    "tab_industrial_works",
    "tab_pathfinder",
    "tab_preview_multibox",
    "tab_teamwork_fc",
    "teamwork_history_escalations",
    "teamwork_history_run",
    # Exact formatting example requested for ESI name resolution and the
    # familiar short accounting label used in Teamwork receipts.
    "teamwork_receipt_extra_placeholder",
    "teamwork_receipt_mail_tax",
    "timers_escalation",
}

# Legitimate words/cognates that happen to be written exactly like English in
# the target language.  Keeping this per-language prevents a fallback in one
# language from being hidden merely because the same word is valid elsewhere.
IDENTICAL_OK = {
    "pt-BR": {
        "esi_top_button", "my_status", "navigation_route_mode_gates",
        "navigation_target_jumps", "teamwork_history_status",
        "teamwork_payment_total", "my_management_tab", "navigation_route_mode_choose",
    },
    "es": {"battle_reds", "teamwork_payment_total", "map_kill_neutral"},
    "fr": {
        "battle_reds", "history_actions", "history_message",
        "intel_history_message", "map_kill_affiliation", "map_kill_alliance",
        "navigation_point_b_compact", "navigation_route_mode_compact",
        "navigation_route_role", "preview_action_focus", "preview_clients_tab",
        "preview_column_actions", "teamwork_participants",
        "teamwork_participants_title", "teamwork_payment_total", "timers_pause",
        "wormhole_map_detail", "my_navigation_tab", "intel_state_alert",
        "industrial_production",
        "timers_date", "map_kill_classification",
    },
    "de": {
        "history_region", "history_system", "map_compact_panels",
        "map_kill_pilot", "map_kill_region", "map_kill_system", "my_status",
        "preview_clients_tab", "preview_column_hotkey", "preview_height_prefix",
        "teamwork_history_status", "teamwork_person", "timers_system",
        "my_navigation_tab", "preview_name", "map_kill_neutral",
    },
    "it": {"alert_title"},
    "ru": set(),
    "zh-CN": set(),
}

# Direct UI literals which are intentionally not prose.  Any other literal in
# the audited UI APIs must be moved to the translation catalog.
UI_LITERAL_EXACT = {
    "⚙", "⋯", "!", "?", "◯", "—", "X", "🌌",
    "M ISK", "2.5b / 2500m / 2500000000", "00:00", "18:42", "100%",
    "PEARL", "PEARL WebView2 Probe",
}
UI_LITERAL_METHODS = {
    "setText", "setToolTip", "setPlaceholderText", "setWindowTitle",
    "setStatusTip", "setWhatsThis", "addItem", "addTab", "addAction",
    "showMessage", "setTitle", "setHorizontalHeaderLabels",
    "setVerticalHeaderLabels", "setHeaderLabels",
}
UI_LITERAL_CONSTRUCTORS = {
    "QLabel", "QPushButton", "QCheckBox", "QGroupBox", "QRadioButton",
    "QAction", "QToolButton", "QTableWidgetItem", "QListWidgetItem",
    "QTreeWidgetItem",
}

# Strongly Portuguese fragments that are not legitimate vocabulary in the
# corresponding target locale.  This catches the exact class of leak that
# prompted 0.8.2 without falsely flagging Spanish/Italian cognates such as
# "mapa", "sistema" or "nave".
PORTUGUESE_LEAK = {
    "en": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível|nave|naves)\\b", re.I),
    "es": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|combustível)\\b", re.I),
    "fr": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível|nave|naves)\\b", re.I),
    "de": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível|nave|naves)\\b", re.I),
    "it": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível)\\b", re.I),
    "ru": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível|nave|naves)\\b", re.I),
    "zh-CN": re.compile(r"\\b(?:personagem|personagens|carregando|configurações|região|regiões|concluíd[oa]|frota|mensagem|opções|histórico|crédito|combustível|nave|naves)\\b", re.I),
}


def fields(value: str) -> tuple[str, ...]:
    found: list[str] = []
    for _literal, field, _spec, _conversion in Formatter().parse(value):
        if field is not None:
            found.append(field.split(".", 1)[0].split("[", 1)[0])
    return tuple(sorted(found))


def source_files() -> list[Path]:
    return sorted(
        p for p in SOURCE_ROOT.rglob("*.py")
        if not p.name.startswith("translations")
    )


def literal_translation_keys() -> dict[str, list[str]]:
    refs: dict[str, list[str]] = defaultdict(list)
    for path in source_files():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            refs["<syntax-error>"].append(f"{path}:{exc.lineno}")
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else fn.id if isinstance(fn, ast.Name) else ""
            if name not in {"tr", "translate", "text"}:
                continue
            index = 1 if name == "translate" else 0
            if len(node.args) <= index:
                continue
            key_arg = node.args[index]
            if isinstance(key_arg, ast.Constant) and isinstance(key_arg.value, str):
                refs[key_arg.value].append(f"{path.relative_to(ROOT)}:{node.lineno}")
    return refs


def _literal_strings(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, ast.JoinedStr):
        # Preserve the literal prose around f-string expressions.  The actual
        # expression value is irrelevant for detecting a hard-coded UI label.
        parts: list[str] = []
        for value in node.values:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                parts.append(value.value)
            elif isinstance(value, ast.FormattedValue):
                parts.append("{…}")
        return ["".join(parts)]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _literal_strings(node.left)
        right = _literal_strings(node.right)
        if len(left) == 1 and len(right) == 1:
            return [left[0] + right[0]]
        return left + right
    if isinstance(node, (ast.List, ast.Tuple)):
        values: list[str] = []
        for item in node.elts:
            values.extend(_literal_strings(item))
        return values
    return []



def _contains_user_prose(value: str) -> bool:
    """Return True when a UI literal contains human-readable prose.

    Dynamic f-strings such as ``f"{value}%"`` and rich-text wrappers around an
    already translated value are formatting, not untranslated copy.
    """
    cleaned = re.sub(r"<[^>]*>", " ", value)
    cleaned = re.sub(r"\{…\}", " ", cleaned)
    cleaned = re.sub(r"&[A-Za-z0-9#]+;", " ", cleaned)
    words = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿА-Яа-яЁё]+", cleaned)
    technical = {"v", "m", "isk", "px", "ly", "j", "adm"}
    return any(word.casefold() not in technical for word in words)

def direct_ui_literals() -> list[str]:
    violations: list[str] = []
    for path in source_files():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else fn.id if isinstance(fn, ast.Name) else ""
            values: list[str] = []
            if name in UI_LITERAL_CONSTRUCTORS:
                values = _literal_strings(node.args[0])
            elif name in {"setHorizontalHeaderLabels", "setVerticalHeaderLabels", "setHeaderLabels"}:
                values = _literal_strings(node.args[0])
            elif name == "addTab":
                for arg in node.args[1:]:
                    values.extend(_literal_strings(arg))
            elif name in UI_LITERAL_METHODS:
                values = _literal_strings(node.args[0])
            # QMessageBox/QInputDialog are static methods: parent is arg 0.
            if name in {"information", "warning", "critical", "question", "getText", "getItem", "getDouble", "getInt"}:
                for arg in node.args[1:3]:
                    values.extend(_literal_strings(arg))
            for raw in values:
                value = raw.strip()
                if not value or value in UI_LITERAL_EXACT or not _contains_user_prose(value):
                    continue
                violations.append(f"{path.relative_to(ROOT)}:{node.lineno}: {name}({raw!r})")
    return violations


def main() -> int:
    errors: list[str] = []
    counts = {lang: len(TRANSLATIONS.get(lang, {})) for lang in LANGUAGES}
    en = TRANSLATIONS["en"]
    en_keys = set(en)

    for lang in LANGUAGES:
        table = TRANSLATIONS.get(lang, {})
        missing = en_keys - set(table)
        extra = set(table) - en_keys
        if missing:
            errors.append(f"{lang}: missing keys: {sorted(missing)}")
        if extra:
            errors.append(f"{lang}: extra keys: {sorted(extra)}")
        for key in sorted(en_keys & set(table)):
            if fields(en[key]) != fields(table[key]):
                errors.append(
                    f"{lang}:{key}: placeholders {fields(table[key])} != EN {fields(en[key])}"
                )

    refs = literal_translation_keys()
    for key, locations in sorted(refs.items()):
        if key == "<syntax-error>":
            errors.append(f"syntax errors while scanning: {locations}")
        elif key not in en_keys:
            errors.append(f"translation key {key!r} is used but missing: {', '.join(locations)}")

    referenced = set(refs) - {"<syntax-error>"}
    for lang in LANGUAGES:
        if lang == "en":
            continue
        table = TRANSLATIONS[lang]
        allowed = LANGUAGE_NEUTRAL_KEYS | IDENTICAL_OK.get(lang, set())
        unexpected = sorted(
            key for key in en_keys
            if key in table and table[key] == en[key] and key not in allowed
        )
        if unexpected:
            errors.append(f"{lang}: unexpected English fallback anywhere in catalog: {unexpected}")

    for lang, pattern in PORTUGUESE_LEAK.items():
        hits = [
            f"{key}={value!r}"
            for key, value in TRANSLATIONS[lang].items()
            if pattern.search(value)
        ]
        if hits:
            errors.append(f"{lang}: possible Portuguese leakage: {hits}")

    literals = direct_ui_literals()
    if literals:
        errors.append("direct user-visible UI literals bypass i18n: " + "; ".join(literals))

    print("PEARL i18n audit")
    print("languages:", ", ".join(LANGUAGES))
    print("keys:", counts)
    print("literal referenced keys:", len(referenced))
    print("direct UI literal violations:", len(literals))
    if errors:
        print("I18N AUDIT: FAILED")
        for error in errors:
            print(" -", error)
        return 1
    print("I18N AUDIT: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
