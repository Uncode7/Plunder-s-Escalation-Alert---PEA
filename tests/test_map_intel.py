from app.map_tool.intel import extract_system_mentions


def test_extracts_single_and_multi_word_system_names():
    systems = {"JITA", "OLD MAN STAR", "GE-8JV", "NEW CALDARI"}
    result = extract_system_mentions("hostiles Jita to New Caldari, Old Man Star clear", systems)
    assert result == {"JITA", "NEW CALDARI", "OLD MAN STAR"}


def test_does_not_accept_prefixes_or_unrelated_tokens():
    systems = {"GE-8JV", "JITA"}
    assert extract_system_mentions("GE camp and JIT something", systems) == set()
    assert extract_system_mentions("GE-8JV x", systems) == {"GE-8JV"}
