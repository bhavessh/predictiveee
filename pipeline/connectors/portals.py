import csv
import hashlib
import json
import os

import requests

_CACHE = {}


def _load_source_text(source_url):
    if not source_url:
        return ""
    if source_url.startswith("http://") or source_url.startswith("https://"):
        res = requests.get(source_url, timeout=30)
        res.raise_for_status()
        return res.text
    with open(source_url, "r", encoding="utf-8") as handle:
        return handle.read()


def _load_rows(source_type, source_url):
    cache_key = f"{source_type}:{source_url}"
    if cache_key in _CACHE:
        return _CACHE[cache_key]

    if not source_url or source_type == "mock":
        _CACHE[cache_key] = []
        return []

    text = _load_source_text(source_url)
    rows = []

    if source_type == "json":
        payload = json.loads(text)
        raw_rows = payload.get("items", payload if isinstance(payload, list) else [])
        for item in raw_rows:
            rows.append(item)
    else:
        reader = csv.DictReader(text.splitlines())
        for row in reader:
            rows.append(row)

    _CACHE[cache_key] = rows
    return rows


def _load_sources_config():
    config_path = os.getenv("MARKET_SOURCES_CONFIG", "")
    if not config_path:
        return []
    text = _load_source_text(config_path)
    payload = json.loads(text)
    return payload.get("sources", []) if isinstance(payload, dict) else []


def _mock_metric(city, zone_name, run_date, suffix, base, span):
    key = f"{city}-{zone_name}-{run_date}-{suffix}"
    seed = int(hashlib.md5(key.encode("utf-8")).hexdigest(), 16) % 100
    return base + (seed % span)


def _find_row_in_rows(rows, city, zone_name):
    city_key = city.lower()
    zone_key = zone_name.lower()
    for row in rows:
        row_city = (row.get("city") or row.get("City") or "").lower()
        row_zone = (row.get("zone") or row.get("Zone") or "").lower()
        if row_city == city_key and row_zone == zone_key:
            return row
    return None


def _metric_from_row(row, metric_name):
    if not row:
        return None

    if metric_name == "listing_density":
        value = float(row.get("listing_count", row.get("listing", 0)) or 0)
        return max(0, min(100, value))

    if metric_name == "pricing_velocity":
        ready = float(row.get("price_ready", row.get("ready_price", 0)) or 0)
        under = float(
            row.get("price_under_construction", row.get("under_price", 0)) or 0
        )
        if under <= 0:
            return 0
        percent = ((ready - under) / under) * 100
        return max(0, min(100, percent))

    if metric_name == "rental_absorption":
        if row.get("rental_absorption") is not None:
            value = float(row.get("rental_absorption") or 0)
            return max(0, min(100, value))

        rented = float(row.get("rented_units", 0) or 0)
        supply = float(row.get("total_supply", 0) or 0)
        if supply <= 0:
            return 0
        percent = (rented / supply) * 100
        return max(0, min(100, percent))

    return None


def _get_weighted_metric(city, zone_name, metric_name):
    sources = _load_sources_config()
    if not sources:
        source_type = os.getenv("MARKET_SOURCE_TYPE", "mock").lower()
        source_url = os.getenv("MARKET_SOURCE_URL", "")
        rows = _load_rows(source_type, source_url)
        return _metric_from_row(_find_row_in_rows(rows, city, zone_name), metric_name)

    weighted = 0.0
    weight_sum = 0.0
    for source in sources:
        source_type = (source.get("type") or "").lower()
        source_url = source.get("url") or ""
        weight = float(source.get("weight", 1))
        rows = _load_rows(source_type, source_url)
        row = _find_row_in_rows(rows, city, zone_name)
        value = _metric_from_row(row, metric_name)
        if value is None:
            continue
        weighted += value * weight
        weight_sum += weight

    if weight_sum == 0:
        return None
    return weighted / weight_sum


def listing_density(city, zone_name, run_date):
    value = _get_weighted_metric(city, zone_name, "listing_density")
    if value is None:
        return _mock_metric(city, zone_name, run_date, "listing", 20, 80)
    return value


def pricing_velocity(city, zone_name, run_date):
    value = _get_weighted_metric(city, zone_name, "pricing_velocity")
    if value is None:
        return _mock_metric(city, zone_name, run_date, "pricing", 10, 90)
    return value


def rental_absorption(city, zone_name, run_date):
    value = _get_weighted_metric(city, zone_name, "rental_absorption")
    if value is None:
        return _mock_metric(city, zone_name, run_date, "rental", 15, 85)
    return value
