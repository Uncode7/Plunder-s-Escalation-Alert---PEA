from __future__ import annotations

from html import escape
from typing import Iterable

# EVE Mail's editor does not accept arbitrary web colors.  Keep this palette
# limited to the exact RGB values exposed by the in-game color picker and use
# EVE's AARRGGBB form when generating mail markup.
EVE_MAIL_COLORS: dict[str, str] = {
    "white": "#ffffffff",
    "light_gray": "#ffb2b2b2",
    "dark_gray": "#ff4c4c4c",
    "black": "#ff000000",
    "yellow": "#ffffff00",
    "green": "#ff00ff00",
    "red": "#ffff0000",
    "blue": "#ff0000ff",
    "olive": "#ff7f7f00",
    "dark_green": "#ff007f00",
    "dark_red": "#ff7f0000",
    "navy": "#ff00007f",
    "purple": "#ff7f007f",
    "cyan": "#ff00ffff",
    "magenta": "#ffff00ff",
    "azure": "#ff007fff",
}

# Values used by PEARL 0.8.5 before the in-game palette restriction was
# confirmed.  Normalize them so an existing config cannot keep producing
# invisible colored text after updating.
_LEGACY_COLOR_ALIASES: dict[str, str] = {
    "#ff5555": EVE_MAIL_COLORS["red"],
    "#55dd88": EVE_MAIL_COLORS["green"],
    "#ffd166": EVE_MAIL_COLORS["yellow"],
    "#ffffff": EVE_MAIL_COLORS["white"],
    "#66d9ef": EVE_MAIL_COLORS["cyan"],
    "#ff9f43": EVE_MAIL_COLORS["yellow"],
    "#b8c0c8": EVE_MAIL_COLORS["light_gray"],
}


def safe_eve_color(value: object, fallback: str) -> str:
    candidate = str(value or "").strip().lower()
    candidate = _LEGACY_COLOR_ALIASES.get(candidate, candidate)
    allowed = {color.lower(): color for color in EVE_MAIL_COLORS.values()}
    fallback_candidate = str(fallback or "").strip().lower()
    fallback_candidate = _LEGACY_COLOR_ALIASES.get(fallback_candidate, fallback_candidate)
    return allowed.get(candidate, allowed.get(fallback_candidate, EVE_MAIL_COLORS["white"]))


def format_isk(value: object) -> str:
    try:
        amount = int(round(float(value or 0)))
    except (TypeError, ValueError):
        amount = 0
    return f"{amount:,}".replace(",", ".") + " ISK"


def payment_member_names(payouts: Iterable[dict[str, object]]) -> list[str]:
    return list(dict.fromkeys(
        str(row.get("name", "") or "").strip()
        for row in payouts
        if isinstance(row, dict) and str(row.get("name", "") or "").strip()
    ))


def _colored(text: str, color: str, *, bold: bool = False) -> str:
    content = f"<b>{text}</b>" if bold else text
    return f'<font size="14" color="{color}">{content}</font>'



def build_teamwork_receipt_text(
    payouts: Iterable[dict[str, object]],
    *,
    total_sale_isk: int,
    intro: str = "",
    footer: str = "",
    title: str = "Teamwork FC — Paid 10-10 Credit",
    tax_label: str = "tax",
    reimbursement_label: str = "reimbursement",
    profit_label: str = "profit",
    total_label: str = "Total escalations in loot",
) -> str:
    """Plain-text twin of the EVE Mail receipt for history/clipboard use."""
    lines = [str(title or "").strip(), ""]
    if str(intro or "").strip():
        lines.extend([str(intro).strip(), ""])
    for row in payouts:
        if not isinstance(row, dict):
            continue
        name = str(row.get("name", "") or "").strip()
        if not name:
            continue
        gross = int(row.get("gross_payout_isk", row.get("payout_isk", 0)) or 0)
        deduction = int(row.get("reimbursement_deduction_isk", 0) or 0)
        reimbursement = int(row.get("reimbursement_receive_isk", 0) or 0)
        final_payment = int(row.get("payout_isk", gross - deduction + reimbursement) or 0)
        actual_profit = int(row.get("actual_profit_isk", gross) or 0)
        adjustments: list[str] = []
        if deduction > 0:
            adjustments.append(f"{tax_label} - {format_isk(deduction)}")
        if reimbursement > 0:
            adjustments.append(f"{reimbursement_label} + {format_isk(reimbursement)}")
        adjustments.append(f"{profit_label} - {format_isk(actual_profit)}")
        suffix = f" ({') ('.join(adjustments)})" if adjustments else ""
        lines.append(f"{name}: {format_isk(final_payment)}{suffix}")
    lines.extend(["", f"{total_label}: {format_isk(total_sale_isk)}"] )
    if str(footer or "").strip():
        lines.extend(["", str(footer).strip()])
    return "\n".join(lines)

def build_teamwork_receipt_html(
    payouts: Iterable[dict[str, object]],
    *,
    total_sale_isk: int,
    intro: str = "",
    footer: str = "",
    tax_color: str = EVE_MAIL_COLORS["red"],
    net_color: str = EVE_MAIL_COLORS["green"],
    total_color: str = EVE_MAIL_COLORS["yellow"],
    title: str = "Teamwork FC — Paid 10-10 Credit",
    tax_label: str = "tax",
    reimbursement_label: str = "reimbursement",
    profit_label: str = "profit",
    total_label: str = "Total escalations in loot",
) -> str:
    tax_color = safe_eve_color(tax_color, EVE_MAIL_COLORS["red"])
    net_color = safe_eve_color(net_color, EVE_MAIL_COLORS["green"])
    total_color = safe_eve_color(total_color, EVE_MAIL_COLORS["yellow"])
    lines = [f"<b>{escape(str(title or '').strip())}</b>", ""]
    if str(intro or "").strip():
        lines.extend([escape(str(intro).strip()).replace("\n", "<br>"), ""])
    for row in payouts:
        if not isinstance(row, dict):
            continue
        name = escape(str(row.get("name", "") or "").strip())
        if not name:
            continue
        gross = int(row.get("gross_payout_isk", row.get("payout_isk", 0)) or 0)
        deduction = int(row.get("reimbursement_deduction_isk", 0) or 0)
        reimbursement = int(row.get("reimbursement_receive_isk", 0) or 0)
        # This is the amount actually transferred to the pilot. Reimbursement
        # is part of the transfer, but it is not profit from the 10/10 runs.
        final_payment = int(row.get("payout_isk", gross - deduction + reimbursement) or 0)
        actual_profit = int(row.get("actual_profit_isk", gross) or 0)
        adjustments: list[str] = []
        if deduction > 0:
            adjustments.append(_colored(f"{escape(str(tax_label))} - {format_isk(deduction)}", tax_color))
        if reimbursement > 0:
            adjustments.append(_colored(f"{escape(str(reimbursement_label))} + {format_isk(reimbursement)}", net_color))
        adjustments.append(_colored(f"{escape(str(profit_label))} - {format_isk(actual_profit)}", net_color))
        lines.append(f"<b>{name}</b>: {format_isk(final_payment)} ({') ('.join(adjustments)})")
    lines.extend([
        "",
        f"{escape(str(total_label))}: {_colored(format_isk(total_sale_isk), total_color, bold=True)}",
    ])
    if str(footer or "").strip():
        lines.extend(["", escape(str(footer).strip()).replace("\n", "<br>")])
    return "<br>".join(lines)
