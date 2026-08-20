from __future__ import annotations

from dataclasses import dataclass
import json
import urllib.parse
import urllib.request
from typing import Iterable

JITA_44_STATION_ID = 60003760
FUZZWORK_AGGREGATES_URL = "https://market.fuzzwork.co.uk/aggregates/"
<<<<<<< HEAD
MARKET_USER_AGENT = "PEARL/1.1.0 (Industrial Works Jita estimate)"
=======
MARKET_USER_AGENT = "PEARL/1.0.6 (Industrial Works Jita estimate)"
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4


@dataclass(frozen=True)
class JitaMarketQuote:
    type_id: int
    buy_price: float
    sell_price: float


def _number(value: object) -> float:
    try:
        return max(0.0, float(value or 0.0))
    except (TypeError, ValueError):
        return 0.0


def _side_price(side: object, *, sell: bool) -> float:
    if not isinstance(side, dict):
        return 0.0
    # Fuzzwork's percentile is the 5% market average and is considerably more
    # stable than a single min/max order. Fall back to the top of book when an
    # item has too little depth for a percentile value.
    percentile = _number(side.get("percentile"))
    if percentile > 0:
        return percentile
    return _number(side.get("min" if sell else "max"))


def parse_aggregate_payload(payload: object) -> dict[int, JitaMarketQuote]:
    if not isinstance(payload, dict):
        return {}
    result: dict[int, JitaMarketQuote] = {}
    for raw_type_id, raw in payload.items():
        try:
            type_id = int(raw_type_id)
        except (TypeError, ValueError):
            continue
        if type_id <= 0 or not isinstance(raw, dict):
            continue
        result[type_id] = JitaMarketQuote(
            type_id=type_id,
            buy_price=_side_price(raw.get("buy"), sell=False),
            sell_price=_side_price(raw.get("sell"), sell=True),
        )
    return result


def fetch_jita_quotes(
    type_ids: Iterable[int],
    *,
    timeout: float = 15.0,
    chunk_size: int = 120,
) -> dict[int, JitaMarketQuote]:
    unique = sorted({int(value) for value in type_ids if int(value) > 0})
    if not unique:
        return {}
    quotes: dict[int, JitaMarketQuote] = {}
    size = max(1, min(180, int(chunk_size)))
    for offset in range(0, len(unique), size):
        chunk = unique[offset : offset + size]
        query = urllib.parse.urlencode({
            "station": str(JITA_44_STATION_ID),
            "types": ",".join(str(value) for value in chunk),
        })
        request = urllib.request.Request(
            f"{FUZZWORK_AGGREGATES_URL}?{query}",
            headers={"User-Agent": MARKET_USER_AGENT, "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=max(5.0, float(timeout))) as response:
            payload = json.loads(response.read().decode("utf-8"))
        quotes.update(parse_aggregate_payload(payload))
    return quotes
