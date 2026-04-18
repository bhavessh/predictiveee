def min_max_normalize(values):
    if not values:
        return []
    vmin = min(values)
    vmax = max(values)
    if vmin == vmax:
        return [0.5 for _ in values]
    return [(v - vmin) / (vmax - vmin) for v in values]


def score_zones(zones, weights=None):
    if weights is None:
        weights = {
            "municipal_declarations": 0.35,
            "listing_density": 0.25,
            "pricing_velocity": 0.25,
            "rental_absorption": 0.15
        }

    metrics = {
        key: [z["metrics"][key] for z in zones] for key in weights
    }

    normalized = {k: min_max_normalize(v) for k, v in metrics.items()}

    for idx, zone in enumerate(zones):
        score = 0.0
        for key, weight in weights.items():
            score += normalized[key][idx] * weight
        zone["score"] = round(score * 100, 2)

    return zones
