import argparse
from datetime import date

from config import API_BASE_URL, CITY_ZONES, RUN_DATE
from connectors.municipal import municipal_signal
from connectors.portals import (listing_density, pricing_velocity,
                                rental_absorption)
from scoring import score_zones
from storage import push_to_api


def build_zone_metrics(city, zone_name, run_date):
    return {
        "municipal_declarations": float(municipal_signal(city, zone_name, run_date)),
        "listing_density": float(listing_density(city, zone_name, run_date)),
        "pricing_velocity": float(pricing_velocity(city, zone_name, run_date)),
        "rental_absorption": float(rental_absorption(city, zone_name, run_date))
    }


def build_payload(city, run_date):
    zones = []
    for zone in CITY_ZONES[city]:
        metrics = build_zone_metrics(city, zone["name"], run_date)
        zones.append({
            "city": city,
            "name": zone["name"],
            "geo": {"lat": zone["lat"], "lng": zone["lng"]},
            "metrics": metrics,
            "score": 0.0,
            "sourceTimestamp": run_date
        })
    return score_zones(zones)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", help="City name (NCR, Jaipur, Pune, Hyderabad)")
    parser.add_argument("--all", action="store_true", help="Process all cities")
    args = parser.parse_args()

    run_date = RUN_DATE or str(date.today())

    if args.all:
        for city in CITY_ZONES:
            zones = build_payload(city, run_date)
            push_to_api(API_BASE_URL, zones)
        print("Ingested all cities")
        return

    if not args.city:
        raise SystemExit("Provide --city or --all")

    city = args.city.strip()
    if city not in CITY_ZONES:
        raise SystemExit("Unknown city")

    zones = build_payload(city, run_date)
    push_to_api(API_BASE_URL, zones)
    print(f"Ingested {city}")


if __name__ == "__main__":
    main()
