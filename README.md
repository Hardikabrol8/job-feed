# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Backend track
```
python -m jobfeed.api                     # http://localhost:8000
curl "localhost:8000/jobs?city=Pune&q=analyst"
curl "localhost:8000/jobs?fresher=false"  # all experience levels
```
Python: `from jobfeed.feed import load, search; search(load(), city="Pune", role_contains="analyst")`.
Deploy: Render/Railway/Heroku read `render.yaml` / `Procfile` (`gunicorn jobfeed.api:app`).
