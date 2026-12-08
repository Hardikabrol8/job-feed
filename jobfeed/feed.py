"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

# Keys are lower-case: lookups are done on the lower-cased city.
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path=None):
    # Resolve relative to the repo, not the current working directory.
    with open(path or DEFAULT_PATH, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join((city or "").split())  # trim + collapse inner whitespace
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs", "1-3 years", "0 to 1 year", "5+ years": the FIRST number is the minimum.
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _clean(text):
    return " ".join((text or "").split()).casefold()


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Case, extra spaces and city aliases ("pune"/"PUNE", "Bangalore"/"Bengaluru")
    are ignored. The first listing is kept, order is preserved.
    """
    seen, out = set(), []
    for j in jobs:
        k = (_clean(j.get("company")), _clean(j.get("title")), _clean(normalize_city(j.get("city"))))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"]))
            for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned jobs, newest first, optionally filtered.

    city           - matches after normalising, so "bangalore", "Bengaluru", "PUNE" all work
    role_contains  - case-insensitive substring of the job title
    fresher_only   - keep only posts that accept 0-1 years (default True)
    Works on raw or already-cleaned jobs and never mutates its input.
    """
    cleaned = [dict(j, city=normalize_city(j["city"]))
               for j in dedupe(jobs)]
    if fresher_only:
        cleaned = [j for j in cleaned if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        cleaned = [j for j in cleaned if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        cleaned = [j for j in cleaned if q in " ".join(j["title"].split()).casefold()]
    # Newest first; ISO dates sort as strings. id is a stable tie-break.
    cleaned.sort(key=lambda j: str(j.get("id", "")))
    cleaned.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return cleaned
