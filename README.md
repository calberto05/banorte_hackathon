## Environment Setup

Create a `.env` file in the project root with the following keys:

```
# OpenAI
API_KEY=sk-xxxx

# Google Maps
# Server-side key for Places/Directions. Keep secret; never ship to frontend.
GOOGLE_MAPS_SERVER_KEY=AIzaSy...server

# Browser key for Maps JavaScript API. Lock it via HTTP referrer restrictions.
GOOGLE_MAPS_BROWSER_KEY=AIzaSy...browser
```

Notes:
- Restrict `GOOGLE_MAPS_SERVER_KEY` to your server IPs and limit APIs to Places/Directions.
- Restrict `GOOGLE_MAPS_BROWSER_KEY` by HTTP referrers (your domain) and limit APIs to Maps JavaScript.

Create virutal environment (optional)
```
python -m venv venv
```

Install dependencies:

```
pip install -r requirements.txt
```

Run app:

```
python app.py
```


