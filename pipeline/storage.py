import requests


def push_to_api(api_base_url, zones):
    url = f"{api_base_url}/api/ingest"
    payload = {"zones": zones}
    res = requests.post(url, json=payload, timeout=30)
    res.raise_for_status()
    return res.json()
