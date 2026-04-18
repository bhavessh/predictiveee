import csv
import hashlib
import json
import os
import xml.etree.ElementTree as ET
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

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


def _load_items(
    source_type,
    source_url,
    default_city="",
    default_zone="",
    selector=None,
    href_attr=None,
    text_attr=None,
    limit=200
):
    cache_key = f"{source_type}:{source_url}"
    if cache_key in _CACHE:
        return _CACHE[cache_key]

    if not source_url or source_type == "mock":
        _CACHE[cache_key] = []
        return []

    text = _load_source_text(source_url)
    items = []

    if source_type == "json":
        payload = json.loads(text)
        raw_items = payload.get("items", payload if isinstance(payload, list) else [])
        for item in raw_items:
            items.append(
                {
                    "title": (item.get("title") or "").strip(),
                    "description": (item.get("description") or "").strip(),
                    "city": (item.get("city") or default_city or "").strip(),
                    "zone": (item.get("zone") or default_zone or "").strip()
                }
            )
    elif source_type == "csv":
        reader = csv.DictReader(text.splitlines())
        for row in reader:
            items.append(
                {
                    "title": (row.get("title") or "").strip(),
                    "description": (row.get("description") or "").strip(),
                    "city": (row.get("city") or default_city or "").strip(),
                    "zone": (row.get("zone") or default_zone or "").strip()
                }
            )
    elif source_type == "html":
        soup = BeautifulSoup(text, "html.parser")
        elements = soup.select(selector) if selector else soup.find_all("a")
        for element in elements[:limit]:
            if text_attr and text_attr != "text":
                title = (element.get(text_attr) or "").strip()
            else:
                title = (element.get_text(strip=True) or "").strip()
            href_key = href_attr or "href"
            href = (element.get(href_key) or "").strip()
            if href:
                href = urljoin(source_url, href)
            if not title and not href:
                continue
            items.append(
                {
                    "title": title,
                    "description": href,
                    "city": (default_city or "").strip(),
                    "zone": (default_zone or "").strip()
                }
            )
    else:
        root = ET.fromstring(text)
        for entry in root.findall(".//item"):
            title = entry.findtext("title") or ""
            desc = entry.findtext("description") or ""
            items.append(
                {
                    "title": title.strip(),
                    "description": desc.strip(),
                    "city": (default_city or "").strip(),
                    "zone": (default_zone or "").strip()
                }
            )

    _CACHE[cache_key] = items
    return items


def _load_sources_config():
    config_path = os.getenv("MUNICIPAL_SOURCES_CONFIG", "")
    if not config_path:
        return []
    text = _load_source_text(config_path)
    payload = json.loads(text)
    return payload.get("sources", []) if isinstance(payload, dict) else []


def _mock_signal(city, zone_name, run_date):
    key = f"{city}-{zone_name}-{run_date}-municipal"
    seed = int(hashlib.md5(key.encode("utf-8")).hexdigest(), 16) % 100
    return 30 + (seed % 70)


def _count_items(items, city, zone_name, keyword_list):
    city_key = city.lower()
    zone_key = zone_name.lower()
    count = 0

    for item in items:
        text = f"{item.get('title','')} {item.get('description','')}".lower()
        if not any(k in text for k in keyword_list):
            continue

        item_city = (item.get("city") or "").lower()
        item_zone = (item.get("zone") or "").lower()

        if item_city and item_city != city_key:
            continue
        if item_zone and item_zone != zone_key:
            continue
        if (city_key in text) or (zone_key in text) or item_city or item_zone:
            count += 1
    return count


def municipal_signal(city, zone_name, run_date):
    default_keywords = os.getenv(
        "MUNICIPAL_KEYWORDS",
        "metro,road,roads,utility,utilities,sewage,water,drainage,transport,hub"
    )
    default_keyword_list = [
        k.strip().lower() for k in default_keywords.split(",") if k.strip()
    ]

    sources = _load_sources_config()
    if not sources:
        source_type = os.getenv("MUNICIPAL_SOURCE_TYPE", "mock").lower()
        source_url = os.getenv("MUNICIPAL_SOURCE_URL", "")
        default_city = os.getenv("MUNICIPAL_SOURCE_CITY", "")
        default_zone = os.getenv("MUNICIPAL_SOURCE_ZONE", "")
        selector = os.getenv("MUNICIPAL_SOURCE_SELECTOR", "") or None
        href_attr = os.getenv("MUNICIPAL_SOURCE_HREF_ATTR", "") or None
        text_attr = os.getenv("MUNICIPAL_SOURCE_TEXT_ATTR", "") or None
        limit = int(os.getenv("MUNICIPAL_SOURCE_LIMIT", "200"))
        items = _load_items(
            source_type,
            source_url,
            default_city,
            default_zone,
            selector,
            href_attr,
            text_attr,
            limit
        )
        if not items:
            return _mock_signal(city, zone_name, run_date)
        count = _count_items(items, city, zone_name, default_keyword_list)
        score = min(100, 10 + count * 12)
        return max(0, score)

    weighted_count = 0.0
    weight_sum = 0.0
    for source in sources:
        source_type = (source.get("type") or "").lower()
        source_url = source.get("url") or ""
        default_city = source.get("city") or ""
        default_zone = source.get("zone") or ""
        selector = source.get("selector")
        href_attr = source.get("href_attr")
        text_attr = source.get("text_attr")
        limit = int(source.get("limit", 200))
        weight = float(source.get("weight", 1))
        keywords = source.get("keywords") or default_keywords
        keyword_list = [
            k.strip().lower() for k in str(keywords).split(",") if k.strip()
        ]

        items = _load_items(
            source_type,
            source_url,
            default_city,
            default_zone,
            selector,
            href_attr,
            text_attr,
            limit
        )
        if not items:
            continue
        count = _count_items(items, city, zone_name, keyword_list)
        weighted_count += count * weight
        weight_sum += weight

    if weight_sum == 0:
        return _mock_signal(city, zone_name, run_date)

    normalized = weighted_count / weight_sum
    score = min(100, 10 + normalized * 12)
    return max(0, score)
