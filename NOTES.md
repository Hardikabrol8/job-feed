# NOTES
- Broke: min_years read the LAST number ("0-2 yrs" -> 2), so freshers vanished; city aliases and dedupe were case-sensitive.
- Changed: min_years takes the FIRST number; normalize_city looks up aliases lower-case; dedupe ignores case/spaces and city aliases, so utm_ URLs no longer matter.
- Added search() in jobfeed/feed.py (city, title substring, fresher_only; newest first) and GET /jobs?city=&q= in jobfeed/api.py (plain WSGI, no deps; optional fresher=false).
- Also: load() resolves the data path from the repo, not the working directory. Added tests/test_search.py; original tests untouched. 11 pass.
- Threw away: Flask (not needed), fuzzy search (title substring only), the frontend track (task says ONE).
- Could not do: deploy from my sandbox; config is included (Procfile, render.yaml), not live yet.
- Known limit: 72 duplicate groups exist and 28 disagree on experience (e.g. "Fresher" vs "5+ years"); I keep the first listing, so a fresher post can be hidden.
- Known limit: dedupe keys on company+title+city only; same title with a different URL is treated as the same post.
- Also: `pytest -q` failed with "No module named jobfeed" because pytest did not put the repo root on the path. Fixed with an empty `conftest.py`.
