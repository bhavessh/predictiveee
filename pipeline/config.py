import os
from datetime import date

API_BASE_URL = os.getenv("https://predictiveee.onrender.com", "http://localhost:4000")
RUN_DATE = os.getenv("RUN_DATE", str(date.today()))

MUNICIPAL_SOURCE_TYPE = os.getenv("MUNICIPAL_SOURCE_TYPE", "mock")
MUNICIPAL_SOURCE_URL = os.getenv("MUNICIPAL_SOURCE_URL", "")
MUNICIPAL_SOURCES_CONFIG = os.getenv("MUNICIPAL_SOURCES_CONFIG", "")
MARKET_SOURCE_TYPE = os.getenv("MARKET_SOURCE_TYPE", "mock")
MARKET_SOURCE_URL = os.getenv("MARKET_SOURCE_URL", "")
MARKET_SOURCES_CONFIG = os.getenv("MARKET_SOURCES_CONFIG", "")

CITY_ZONES = {
    "NCR": [
        {"name": "Gurugram", "lat": 28.4595, "lng": 77.0266},
        {"name": "Noida", "lat": 28.5355, "lng": 77.3910},
        {"name": "Dwarka", "lat": 28.5916, "lng": 77.0460},
        {"name": "Faridabad", "lat": 28.4089, "lng": 77.3178}
    ],
    "Jaipur": [
        {"name": "Vaishali Nagar", "lat": 26.9124, "lng": 75.7354},
        {"name": "Mansarovar", "lat": 26.8458, "lng": 75.7883},
        {"name": "Jagatpura", "lat": 26.8261, "lng": 75.8516},
        {"name": "Tonk Road", "lat": 26.8548, "lng": 75.7873}
    ],
    "Pune": [
        {"name": "Hinjawadi", "lat": 18.5913, "lng": 73.7389},
        {"name": "Wakad", "lat": 18.5970, "lng": 73.7610},
        {"name": "Kharadi", "lat": 18.5515, "lng": 73.9397},
        {"name": "Baner", "lat": 18.5590, "lng": 73.7867}
    ],
    "Hyderabad": [
        {"name": "Gachibowli", "lat": 17.4401, "lng": 78.3489},
        {"name": "Kondapur", "lat": 17.4675, "lng": 78.3673},
        {"name": "Kompally", "lat": 17.5407, "lng": 78.4905},
        {"name": "Uppal", "lat": 17.4007, "lng": 78.5597}
    ]
}
