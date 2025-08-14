
# SnipLink — URL Shortener

A clean Flask-based URL shortener with stats and QR codes.

## Features
- Paste a long URL → get a short link like `http://127.0.0.1:5000/abc123`
- Optional custom alias and expiry
- Click tracking and basic stats page
- QR code endpoint for each short link
- Recent links list
- Simple, modern Tailwind UI
- REST API: `POST /api/shorten` with JSON `{ "url": "https://example.com", "custom_alias": "my-link", "expiry_days": 30 }`

## Run Locally (Python)
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export FLASK_APP=wsgi:app  # Windows PowerShell: $env:FLASK_APP="wsgi:app"
flask run --host=0.0.0.0 --port=5000
```

## Docker (One-Command Start)
```bash
docker compose up --build
```

Then open http://127.0.0.1:5000

## Deployment
- **Render.com / Railway.app / Fly.io**: use `gunicorn -w 2 -b 0.0.0.0:5000 wsgi:app` as the start command.
- Set `PREFERRED_URL_SCHEME=https` in env for https short links.
- Optionally set `SERVER_NAME=your.domain` for absolute URL generation in some reverse-proxy setups.

## Project Layout
```
.
├─ app/
│  ├─ __init__.py
│  ├─ settings.py
│  ├─ models.py
│  ├─ routes.py
│  ├─ templates/
│  │  ├─ base.html
│  │  ├─ index.html
│  │  ├─ stats.html
│  │  ├─ expired.html
│  │  └─ 404.html
│  └─ static/
│     └─ script.js
├─ wsgi.py
├─ requirements.txt
├─ Dockerfile
├─ docker-compose.yml
└─ README.md
```

## Notes
- This demo stores data in SQLite. For production, use Postgres and set `DATABASE_URL` appropriately.
- For uniqueness, custom aliases accept letters, numbers, and hyphens. Random codes are 6–9 chars.
- IP and user-agent are stored only to demonstrate metadata and can be removed if undesired.
```

