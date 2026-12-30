#!/usr/bin/env python3
"""Search job feeds, filter and rank against my-data/profile.json, write my-data/shortlist.json.
  python3 jobs.py                          search
  python3 jobs.py mark URL applied|rejected   never show that job again
  python3 jobs.py test                     self-check
"""
import hashlib, html, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "my-data"
CACHE_HOURS = 6  # Remotive asks for at most 4 fetches a day
WORLD = r"worldwide|anywhere|global|international"

def get(url, **q):
    if q: url += "?" + urllib.parse.urlencode(q)
    saved = DATA / "cache" / hashlib.sha256(url.encode()).hexdigest()
    if saved.exists() and time.time() - saved.stat().st_mtime < CACHE_HOURS * 3600: return saved.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 job-buddy"})
    body = urllib.request.urlopen(req, timeout=30).read()
    saved.parent.mkdir(parents=True, exist_ok=True)
    saved.write_bytes(body)
    return body

def text(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))).strip()

def ts(v):
    if isinstance(v, (int, float)): return v
    try: return datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()  # Python < 3.11 rejects "Z"
    except ValueError: return parsedate_to_datetime(v).timestamp()

def contract(kind, title=""):
    s = f"{kind} {title}".lower()
    if re.search(r"\bintern(ship)?\b|working student|werkstudent|praktik", s): return "internship"
    if re.search(r"contract|freelance|b2b", s): return "b2b"
    if re.search(r"part.?time|teilzeit", s): return "part-time"
    if re.search(r"full.?time|permanent|berufserfahren|vollzeit", s): return "full-time"
    return "unknown"

def job(src, title, company, url, loc, kind, date, desc, remote=True, salary=""):
    return dict(source=src, title=text(title), company=text(company), url=url, location=text(loc) or "not stated",
                contract=contract(kind, title), posted=ts(date), description=text(desc), remote=remote, salary=salary)

def himalayas(q, country):
    for page in (1, 2, 3):
        for j in json.loads(get("https://himalayas.app/jobs/api/search", q=q, page=page, country=country))["jobs"]:
            pay = f"{j['minSalary']}-{j['maxSalary']} {j['currency']} {j['salaryPeriod']}" if j.get("minSalary") else ""
            yield job("Himalayas", j["title"], j["companyName"], j["guid"], ", ".join(j["locationRestrictions"] or ["Worldwide"]),
                      j["employmentType"], j["pubDate"], j["description"], salary=pay)

def remotive(_):
    for j in json.loads(get("https://remotive.com/api/remote-jobs"))["jobs"]:
        yield job("Remotive", j["title"], j["company_name"], j["url"], j["candidate_required_location"], j["job_type"],
                  j["publication_date"], j["description"], salary=j.get("salary") or "")

def jobicy(q):
    for j in json.loads(get("https://jobicy.com/api/v2/remote-jobs", count=50, tag=q)).get("jobs", []):
        yield job("Jobicy", j["jobTitle"], j["companyName"], j["url"], j["jobGeo"], " ".join(j["jobType"]), j["pubDate"], j["jobDescription"])

def remoteok(_):
    for j in json.loads(get("https://remoteok.com/api"))[1:]:
        pay = f"{j['salary_min']}-{j['salary_max']} USD" if j.get("salary_min") else ""
        yield job("Remote OK", j["position"], j["company"], j["url"], j.get("location"), "", j["epoch"], j["description"], salary=pay)

def arbeitnow(_):
    for page in (1, 2, 3):
        for j in json.loads(get("https://www.arbeitnow.com/api/job-board-api", page=page))["data"]:
            yield job("Arbeitnow", j["title"], j["company_name"], j["url"], j["location"], " ".join(j["job_types"]),
                      j["created_at"], j["description"], remote=j["remote"])

def wwr(_):
    for i in ET.fromstring(get("https://weworkremotely.com/remote-jobs.rss")).iter("item"):
        f = lambda t: i.findtext(t) or ""
        company, _sep, title = f("title").partition(": ")
        yield job("We Work Remotely", title or company, company, f("guid"), f("region") or f("country"), f("type"), f("pubDate"), f("description"))

PER_QUERY, ONCE = (himalayas, jobicy), (remotive, remoteok, arbeitnow, wwr)

def has(term, s): return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", s, re.I) is not None

def reject(j, p):
    """Reason to drop the job, or None."""
    if j["contract"] != "unknown" and j["contract"] not in p["contracts"]: return "contract"
    if (time.time() - j["posted"]) / 86400 > p["max_age_days"]: return "old"
    if any(has(w, j["title"]) for w in p["exclude_title_words"]): return "excluded word"
    if any(has(c, j["company"]) for c in p["skip_companies"]): return "skipped company"
    places = p["accepted_locations"]
    here = any(has(x, j["location"]) for x in places)
    if j["remote"]:
        if not (here or j["location"] == "not stated" or re.search(WORLD, j["location"], re.I)): return "location"
    elif not here: return "location"

def years(j):
    """Largest "N+ years" the ad asks for (rough: may pick up company history)."""
    return max((int(n) for n in re.findall(r"\b(\d{1,2})\s*\+\s*years", j["description"])), default=0)

def score(j, p):
    title = max((1.0 if has(r, j["title"]) else
                 0.8 * sum(has(w, j["title"]) for w in r.split()) / len(r.split()) for r in p["roles"]), default=0)
    hits = [s for s in p["skills"] if has(s, j["title"] + " " + j["description"])]
    skills = min(len(hits) / min(8, max(1, len(p["skills"]))), 1)
    fresh = max(0, 1 - (time.time() - j["posted"]) / 86400 / p["max_age_days"])
    over = 15 if years(j) > p["max_years_asked"] else 0
    return round(50 * title + 40 * skills + 10 * fresh - over), hits

def shortlist(jobs, p):
    """The best matches overall, plus up to 5 per listed role, so a career change isn't buried under the user's old field."""
    ranked = sorted(jobs, key=lambda j: -j["score"])
    keep = {id(j) for j in ranked[:p["shortlist_size"]]}
    for r in p["roles"]: keep |= {id(j) for j in [j for j in ranked if has(r, j["title"])][:5]}
    return [j for j in ranked if id(j) in keep]

def search():
    if not (DATA / "profile.json").exists(): sys.exit("No my-data/profile.json yet. Copy profile.example.json there and fill it in.")
    p = json.loads((DATA / "profile.json").read_text(encoding="utf-8"))
    log = DATA / "history.json"
    seen = set(json.loads(log.read_text())) if log.exists() else set()
    tasks = [(s, q) for s in PER_QUERY for q in p["roles"]] + [(s, "") for s in ONCE]
    def run(t):
        try: return t, list(t[0](t[1], p["country"]) if t[0] is himalayas else t[0](t[1])), None
        except Exception as e: return t, [], f"{type(e).__name__}: {e}"
    jobs, dropped, counts = {}, {}, {}
    with ThreadPoolExecutor(4) as ex:
        for (src, q), found, err in ex.map(run, tasks):
            if err: print(f"FAILED {src.__name__} {q!r}: {err}")
            counts[src.__name__] = counts.get(src.__name__, 0) + len(found)
            for j in found:
                if j["url"] in seen: continue
                why = reject(j, p)
                if why: dropped[why] = dropped.get(why, 0) + 1; continue
                j["score"], j["matched"] = score(j, p)
                jobs.setdefault((j["company"].lower(), j["title"].lower()), j)
    top = shortlist(jobs.values(), p)
    (DATA / "shortlist.json").write_text(json.dumps(top, indent=1, ensure_ascii=False), encoding="utf-8")
    print("fetched", counts, "| dropped", dropped, "| kept", len(jobs))
    for n, j in enumerate(top, 1):
        print(f"{n:2} [{j['score']}] {j['title']} | {j['company']} | {j['location'][:50]} | {j['contract']} | {j['source']}\n     {', '.join(j['matched'])}\n     {j['url']}")

def mark(url, status):
    if status not in ("applied", "rejected"): sys.exit("status must be applied or rejected")
    log = DATA / "history.json"
    h = json.loads(log.read_text()) if log.exists() else {}
    h[url] = {"status": status, "date": datetime.now().isoformat(timespec="minutes")}
    log.write_text(json.dumps(h, indent=1))

def test():
    p = dict(contracts=["full-time", "b2b"], max_age_days=30, max_years_asked=6, exclude_title_words=["junior"], skip_companies=["Acme"], accepted_locations=["Portugal", "Europe"],
             roles=["backend engineer"], skills=["Go", "C++"])
    mk = lambda **k: job("t", **{**dict(title="Backend Engineer", company="x", url="u", loc="Europe", kind="Full Time", date=time.time(), desc="Go and C++."), **k})
    assert reject(mk(), p) is None and score(mk(), p)[1] == ["Go", "C++"]
    assert reject(mk(loc="Worldwide"), p) is None and reject(mk(loc=""), p) is None
    assert reject(mk(loc="US Only"), p) == "location" and reject(mk(loc="", remote=False), p) == "location"
    assert reject(mk(kind="Part Time"), p) == "contract" and reject(mk(title="Junior Dev"), p) == "excluded word"
    assert reject(mk(date=0), p) == "old" and reject(mk(company="ACME GmbH"), p) == "skipped company"
    assert ts("2026-01-01T00:00:00Z") == ts("Thu, 01 Jan 2026 00:00:00 +0000") == 1767225600
    assert contract("Intern") == "internship" and contract("", "International Lead") == "unknown"
    assert score(mk(), p)[0] > score(mk(title="Chef", desc="Good google"), p)[0]
    assert years(mk(desc="8+ years of Go")) == 8 and score(mk(), p)[0] - score(mk(desc="Go and C++. 8+ years"), p)[0] == 15
    js = [dict(title=t, score=s) for t, s in (("Backend Engineer", 90), ("Backend Engineer", 80), ("Product Manager", 40), ("Chef", 30))]
    assert [j["score"] for j in shortlist(js, dict(shortlist_size=1, roles=["product manager"]))] == [90, 40]
    print("ok")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["test"]: test()
    elif a[:1] == ["mark"] and len(a) == 3: mark(a[1], a[2])
    elif not a: search()
    else: sys.exit(__doc__)
