from app.intel import evaluate_intel_message, normalize_terms


SYSTEMS = {"UALX-3", "Q-S7ZD", "GE-8JV", "JITA"}


def test_empty_trigger_list_alerts_only_inside_danger_zone():
    inside = evaluate_intel_message(
        "neut UALX-3",
        SYSTEMS,
        {"UALX-3", "Q-S7ZD"},
        triggers=(),
    )
    outside = evaluate_intel_message(
        "neut GE-8JV",
        SYSTEMS,
        {"UALX-3", "Q-S7ZD"},
        triggers=(),
    )
    assert inside.should_alert
    assert inside.in_danger
    assert not outside.should_alert
    assert outside.regular_trigger


def test_regular_trigger_clear_ignore_and_always_trigger_are_independent():
    regular = evaluate_intel_message(
        "neutral UALX-3",
        SYSTEMS,
        {"UALX-3"},
        triggers=("neutral", "neut"),
    )
    clear = evaluate_intel_message(
        "UALX-3 clr",
        SYSTEMS,
        {"UALX-3"},
        triggers=("neutral",),
        clear_markers=("clear", "clr"),
    )
    ignored = evaluate_intel_message(
        "status neutral UALX-3",
        SYSTEMS,
        {"UALX-3"},
        triggers=("neutral",),
        ignore_markers=("status",),
    )
    always = evaluate_intel_message(
        "fleet ping GE-8JV",
        SYSTEMS,
        {"UALX-3"},
        triggers=("neutral",),
        always_markers=("fleet ping",),
    )
    assert regular.should_alert
    assert clear.clear and not clear.should_alert
    assert ignored.ignored and not ignored.systems
    assert always.always_trigger and always.should_alert and not always.in_danger


def test_always_trigger_can_alert_without_a_system_name():
    result = evaluate_intel_message(
        "red alert titan bridge",
        SYSTEMS,
        set(),
        always_markers=("red alert",),
    )
    assert result.always_trigger
    assert result.should_alert
    assert result.systems == ()


def test_rule_normalization_accepts_semicolon_comma_and_lines():
    assert normalize_terms("Neut; Neutral, HOSTILE\nNeut") == (
        "neut",
        "neutral",
        "hostile",
    )
