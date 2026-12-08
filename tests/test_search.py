import io, json
from jobfeed.feed import load, search, fresher_feed, normalize_city, min_years, dedupe
from jobfeed.api import app


def call(query=""):
    out = {}
    env = {"REQUEST_METHOD": "GET", "PATH_INFO": "/jobs", "QUERY_STRING": query, "wsgi.input": io.BytesIO()}
    body = b"".join(app(env, lambda s, h: out.update(status=s, headers=dict(h))))
    return out["status"], json.loads(body)


def test_min_years_variants():
    assert min_years("0 to 1 year") == 0 and min_years("0-1 years") == 0
    assert min_years("Freshers welcome") == 0 and min_years("Internship") == 0
    assert min_years("2+ years") == 2 and min_years("3-5 years") == 3
    assert min_years("") is None and min_years(None) is None


def test_city_variants():
    assert normalize_city("  navi   MUMBAI ") == "Mumbai"
    assert normalize_city("Delhi") == "New Delhi"


def test_search_newest_first_and_fresher_only():
    jobs = search(load())
    assert jobs and all(j["city"] == normalize_city(j["city"]) for j in jobs)
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)
    assert all(min_years(j["experience"]) <= 1 for j in jobs)


def test_search_filters_are_case_insensitive():
    a = search(load(), city="pune", role_contains="ANALYST")
    assert a and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in a)
    assert search(load(), city="Bangalore") == search(load(), city="bengaluru")


def test_fresher_only_false_returns_more():
    assert len(search(load(), fresher_only=False)) > len(search(load()))


def test_no_dupes_and_input_not_mutated():
    jobs = load()
    before = json.dumps(jobs)
    out = search(jobs, fresher_only=False)
    assert len(out) == len(dedupe(out))
    assert json.dumps(jobs) == before


def test_search_matches_fresher_feed():
    assert {j["id"] for j in search(load())} == {j["id"] for j in fresher_feed(load())}


def test_endpoint():
    status, data = call("city=Pune&q=analyst")
    assert status.startswith("200") and data == search(load(), city="Pune", role_contains="analyst")
    assert call("")[1] == search(load())
    assert call("city=Atlantis")[1] == []
    assert call("fresher=false")[1] == search(load(), fresher_only=False)
