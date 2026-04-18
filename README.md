# Predictive Urban Growth Modeling

This repo provides a simple MVP stack:
- Backend: Node/Express + MongoDB (API + storage)
- Frontend: React (Vite) for a basic web UI
- Pipeline: Python ingestion + scoring
- Dashboard: Streamlit heatmap + tables

Cities configured: NCR, Jaipur, Pune, Hyderabad.

## Quick start (local)

1) Backend
- cd backend
- copy .env.example to .env and set MONGO_URL
- npm install
- npm run dev

2) Pipeline
- cd pipeline
- python -m venv .venv
- .venv\\Scripts\\activate
- pip install -r requirements.txt
- set API_BASE_URL=http://localhost:4000
- python main.py --all

3) Streamlit dashboard
- cd streamlit_app
- python -m venv .venv
- .venv\\Scripts\\activate
- pip install -r requirements.txt
- set API_BASE_URL=http://localhost:4000
- streamlit run app.py

4) Frontend (optional)
- cd frontend
- npm install
- npm run dev

## Deployment (free tiers)

- Backend: Railway service with MONGO_URL set (Mongo Atlas free tier)
- Pipeline: Railway cron job running `python main.py --all`
- Streamlit: Deploy as a separate Railway service or Streamlit Community Cloud

## Notes on data sources

Public portals and marketplaces may restrict scraping. Use official APIs or licensed data feeds where possible. The connectors in pipeline/connectors are designed to be swapped with official integrations.

## Data source configuration

Set these env vars for the pipeline:

- MUNICIPAL_SOURCE_TYPE: mock | json | csv | rss | html
- MUNICIPAL_SOURCE_URL: http(s) URL or local file path
- MUNICIPAL_SOURCE_CITY: optional default city tag
- MUNICIPAL_SOURCE_ZONE: optional default zone tag
- MUNICIPAL_SOURCE_SELECTOR: optional CSS selector for HTML sources
- MUNICIPAL_SOURCE_HREF_ATTR: optional href attribute name
- MUNICIPAL_SOURCE_TEXT_ATTR: optional text attribute name
- MUNICIPAL_SOURCE_LIMIT: optional max elements to parse
- MUNICIPAL_KEYWORDS: comma-separated keywords
- MUNICIPAL_SOURCES_CONFIG: path to JSON config with multiple sources
- MARKET_SOURCE_TYPE: mock | json | csv
- MARKET_SOURCE_URL: http(s) URL or local file path
- MARKET_SOURCES_CONFIG: path to JSON config with multiple sources

Example local run using sample data:

- set MUNICIPAL_SOURCE_TYPE=json
- set MUNICIPAL_SOURCE_URL=..\\pipeline\\sources\\municipal.example.json
- set MARKET_SOURCE_TYPE=csv
- set MARKET_SOURCE_URL=..\\pipeline\\sources\\market.example.csv

Or using multi-source configs:

- set MUNICIPAL_SOURCES_CONFIG=..\\pipeline\\sources\\municipal.sources.json
- set MARKET_SOURCES_CONFIG=..\\pipeline\\sources\\market.sources.json

Then run:

- python main.py --all
