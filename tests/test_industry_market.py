from app.industry_market import JitaMarketQuote, parse_aggregate_payload


def test_parse_aggregate_payload_prefers_percentile_and_falls_back_to_book() -> None:
    payload = {
        "34": {
            "buy": {"percentile": "3.91", "max": "3.95"},
            "sell": {"percentile": "4.02", "min": "3.99"},
        },
        "35": {
            "buy": {"percentile": "0", "max": "18.2"},
            "sell": {"percentile": "0", "min": "18.4"},
        },
    }
    values = parse_aggregate_payload(payload)
    assert values[34] == JitaMarketQuote(type_id=34, buy_price=3.91, sell_price=4.02)
    assert values[35] == JitaMarketQuote(type_id=35, buy_price=18.2, sell_price=18.4)


def test_parse_aggregate_payload_ignores_invalid_rows() -> None:
    values = parse_aggregate_payload({"bad": {}, "0": {}, "36": "nope"})
    assert values == {}
