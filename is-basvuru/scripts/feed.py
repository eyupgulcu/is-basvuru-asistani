"""Açık ilan kaynakları. tarama.py üzerinden kullanın."""
import argparse, csv, html, json, re, sys, time
import urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from datetime import date, datetime
from pathlib import Path

CV = Path(__file__).resolve().parent.parent
FEED = CV / "feed"
VAULT_TABLE = CV / "takip.csv"
PAUSE = 4  # seconds between queries

# ---- QUERIES: edit here. site "li"=LinkedIn, "in"=Indeed (Indeed supports Türkiye and the EU countries below)
A_TERMS = ["elektrik elektronik mühendisi", "electrical engineer", "yeni mezun mühendis", "teknik destek uzmanı", "otomasyon mühendisi"]
A_LOCS = [("Ankara, Türkiye", False), ("İstanbul, Türkiye", False), ("İzmir, Türkiye", False), ("Antalya, Türkiye", False),
          ("Eskişehir, Türkiye", False), ("Bursa, Türkiye", False), ("Kocaeli, Türkiye", False)]  # True = only hybrid/remote
# A2: AI + software roles in Türkiye (on-site in the A_LOCS cities; all-Türkiye only hybrid/remote)
A2_TERMS = ["yapay zeka", "AI engineer", "LLM", "junior software developer", "yazılım geliştirici", "full stack developer",
            "Next.js", "yazılım destek uzmanı", "ERP danışmanı", "AI automation",
            "forward deployed engineer", "solutions engineer"]
A2_LOCS = A_LOCS + [("Türkiye", True)]
B_TERMS = ["AI operations", "AI trainer Turkish", "Turkish language", "technical support", "customer success",
           "automation specialist", "n8n", "AI automation", "forward deployed engineer", "AI deployment engineer"]
B_LOCS = ["Worldwide", "European Union", "Europe", "Turkey"]
C_TERMS = ["graduate electrical engineer", "junior electrical engineer", "technical support engineer", "field service engineer",
           "junior software engineer visa sponsorship", "AI engineer graduate relocation", "forward deployed engineer"]
C_COUNTRIES = [("Germany", "germany"), ("Netherlands", "netherlands"), ("Ireland", "ireland"), ("Czechia", "czech republic"),
               ("Poland", "poland"), ("Italy", "italy"), ("Austria", "austria")]
RESULTS = 20
C_RESULTS = 15  # description fetch = 1 extra request per job, keep it lighter

# ---- SECTION E: Himalayas API + public ATS boards. Edit the company lists here.
HIMALAYAS_TERMS = ["support", "customer success", "operations", "AI", "annotation", "Turkish", "junior", "engineer", "energy", "sales development"]
HIMALAYAS_SENIORITY = "Entry-level,Mid-level"
# Himalayas API key: optional, read from env HIMALAYAS_API_KEY (never put it in code)
E_DAYS = 14  # ATS/Himalayas postings stay open; look back 14 days, seen.csv keeps repeats out after the first run
ATS = {  # slug (lever "@eu" = api.eu.lever.co)
    "greenhouse": ["cloudflare"],
    "lever": ["spotify"],
    "ashby": ["notion"],
    "workable": [],
}
E_PAUSE = 2
ROLE = re.compile(r"engineer|developer|support|success|solutions?|automation|\bAI\b|\bML\b|data|analyst|operations|specialist|associate|intern|graduate|junior|"
                  r"electrical|electronic|embedded|energy|power|technician|implementation|deployment|forward|customer|technical|yapay|mühendis|uzman|destek", re.I)
TR_LOC = re.compile(r"türkiye|turkey|turkiye|istanbul|ankara|izmir|i̇zmir|bursa|kocaeli|antalya|eskişehir", re.I)
EU_LOC = re.compile(r"germany|netherlands|ireland|czech|poland|italy|austria|spain|portugal|france|berlin|amsterdam|dublin|prague|warsaw|munich|vienna|madrid|lisbon", re.I)
UA = {"User-Agent": "Mozilla/5.0 (job_feed personal use)", "Accept": "application/json"}


def http_json(url, data=None, headers=None, tries=3):
    """GET/POST JSON; retries connection resets (seen on Greenhouse) and 5xx; 4xx (incl. 429) raises at once."""
    body = json.dumps(data).encode() if data is not None else None
    h = dict(UA, **(headers or {}))
    if body:
        h["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h), timeout=40) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code < 500 or i == tries - 1:
                raise
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if i == tries - 1:
                raise
        time.sleep(3 * (i + 1))


def strip_html(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(t or "")))).strip()


def recent(iso_or_ms, days=E_DAYS):
    """True if the date is within `days` (or missing: keep)."""
    if iso_or_ms in (None, ""):
        return True
    try:
        t = iso_or_ms / 1000 if isinstance(iso_or_ms, (int, float)) else datetime.fromisoformat(str(iso_or_ms).replace("Z", "+00:00")).timestamp()
    except Exception:
        return True
    return time.time() - t <= days * 86400


def ats_loc_tag(loc, remote, desc):
    """Location gate for ATS jobs: 'TR' / 'TR-ok' (remote, open to Türkiye) / 'VIZE' (Europe + sponsorship in text) / None."""
    if TR_LOC.search(loc):
        return "TR"
    is_remote = remote or bool(re.search(r"remote|uzaktan|anywhere", loc, re.I))
    if is_remote and not US_ONLY.search(loc) and (TR_OK_LOC.search(loc) or re.fullmatch(r"\W*(remote|anywhere|worldwide)?\W*", loc, re.I)):
        return "TR-ok"
    if EU_LOC.search(loc) and sponsor_tag(desc) == "VIZE":
        return "VIZE"
    return None


def himalayas_ok(j, now=None):
    """drop expired, location-restricted without TR, Senior/Lead/Director-only seniority."""
    now = now or time.time()
    if j.get("expiryDate") and j["expiryDate"] < now:
        return "süresi geçmiş"
    lr = j.get("locationRestrictions") or []
    if lr and not any(re.search(r"^(tr|türkiye|turkey)$", str(x), re.I) for x in lr):
        return "konum kısıtı (TR yok)"
    sen = j.get("seniority") or []
    if sen and not any(x in ("Entry-level", "Mid-level") for x in sen):
        return "kıdemli seviye"
    return None


def extra_jobs(errors):
    """Yield normalized dicts from Himalayas + ATS boards. Every source failure goes to `errors`, never stops the run."""
    key = __import__("os").environ.get("HIMALAYAS_API_KEY")
    hdr = {"Authorization": f"Bearer {key}"} if key else {}
    now = time.time()
    for mode in ({"country": "TR"}, {"worldwide": "true"}):
        for term in HIMALAYAS_TERMS:
            label = f"E | himalayas | {term} | {list(mode)[0]}"
            try:
                q = urllib.parse.urlencode(dict(q=term, seniority=HIMALAYAS_SENIORITY, sort="recent", **mode))
                jobs = http_json("https://himalayas.app/jobs/api/search?" + q, headers=hdr).get("jobs", [])
            except Exception as e:
                errors.append(f"{label}: {type(e).__name__}: {str(e)[:100]}"); time.sleep(E_PAUSE); continue
            for j in jobs:
                if himalayas_ok(j, now) or not recent(j.get("pubDate") and j["pubDate"] * 1000):
                    continue
                lr = j.get("locationRestrictions") or []
                sal = f"{j['minSalary']:g}-{j['maxSalary']:g} {j.get('currency') or ''}/{j.get('salaryPeriod') or ''}" if j.get("minSalary") and j.get("maxSalary") else ""
                yield dict(title=j["title"], company=j.get("companyName", ""), location=", ".join(lr) or "Worldwide", desc=j.get("excerpt", ""),
                           url=j.get("applicationLink") or j.get("guid"), remote=True, date=datetime.fromtimestamp(j["pubDate"]).date().isoformat() if j.get("pubDate") else "",
                           site="himalayas", salary=sal, tag="TR-ok", skip_loc=True)
            time.sleep(E_PAUSE)
    for kind, slugs in ATS.items():
        for slug in slugs:
            label = f"E | {kind} | {slug}"
            try:
                rows = fetch_ats(kind, slug)
            except Exception as e:
                errors.append(f"{label}: {type(e).__name__}: {str(e)[:100]}"); time.sleep(E_PAUSE); continue
            for r in rows:
                r["site"] = f"{kind}:{slug.split('@')[0]}"
                yield r
            time.sleep(E_PAUSE)


def fetch_ats(kind, slug):
    """Normalize one public board to dicts(title, company, location, desc, url, remote, date, salary)."""
    out = []
    if kind == "greenhouse":
        for j in http_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true").get("jobs", []):
            out.append(dict(title=j["title"], company=j.get("company_name") or slug, location=(j.get("location") or {}).get("name", ""), desc=strip_html(j.get("content")),
                            url=j["absolute_url"], remote=False, date=str(j.get("updated_at") or "")[:10], salary="", _d=j.get("updated_at")))
    elif kind == "lever":
        name, _, eu = slug.partition("@")
        for j in http_json(f"https://api{'.eu' if eu else ''}.lever.co/v0/postings/{name}?mode=json"):
            c = j.get("categories") or {}
            locs = " / ".join(dict.fromkeys([c.get("location") or ""] + (c.get("allLocations") or []))).strip(" /")
            out.append(dict(title=j["text"], company=name, location=locs, desc=j.get("descriptionPlain", ""), url=j["hostedUrl"], remote=j.get("workplaceType") == "remote",
                            date=datetime.fromtimestamp(j["createdAt"] / 1000).date().isoformat() if j.get("createdAt") else "", salary="", _d=j.get("createdAt")))
    elif kind == "ashby":
        for j in http_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}").get("jobs", []):
            if j.get("isListed") is False:
                continue
            locs = " / ".join([j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or []])
            out.append(dict(title=j["title"], company=slug, location=locs.strip(" /"), desc=j.get("descriptionPlain", ""), url=j["jobUrl"],
                            remote=bool(j.get("isRemote")) or j.get("workplaceType") == "Remote", date=str(j.get("publishedAt") or "")[:10], salary="", _d=j.get("publishedAt")))
    elif kind == "workable":
        d = http_json(f"https://apply.workable.com/api/v3/accounts/{slug}/jobs", data=dict(query="", location=[], department=[], worktype=[], remote=[]))
        for j in d.get("results", []):
            loc = j.get("location") or {}
            out.append(dict(title=j["title"], company=slug, location=", ".join(x for x in (loc.get("city"), loc.get("region"), loc.get("country")) if x), desc="",
                            url=f"https://apply.workable.com/{slug}/j/{j['shortcode']}/", remote=bool(j.get("remote")) or j.get("workplace") == "remote",
                            date=str(j.get("published") or "")[:10], salary="", _d=j.get("published")))
    else:
        raise ValueError(kind)
    return [r for r in out if recent(r.pop("_d", None))]


SENIOR = re.compile(r"\b(senior|sr\.?|lead|principal|staff|head of|manager|director|kıdemli|müdür|lider\w*)\b", re.I)
YEARS = re.compile(r"\b[5-9]\s*\+\s*(years|yrs)|\bminimum (of )?[5-9]\s*(years|yrs)|\bat least [5-9]\s*(years|yrs)|\b1\d\s*\+\s*years", re.I)
LANG = re.compile(r"fluent (in )?(german|dutch)|(german|dutch) (is )?(required|mandatory|a must)|(german|dutch) (c1|c2|b2)|"
                  r"deutsch\w*[^.\n]{0,30}(c1|c2|b2|fließend|verhandlungssicher|erforderlich)|fließend\w* deutsch|"
                  r"verhandlungssicher\w* deutsch|nederlands\w*[^.\n]{0,30}(vereist|vloeiend|verplicht)|vloeiend nederlands", re.I)
KODTEST = re.compile(r"coding test|technical assessment|live coding|hackerrank|codility", re.I)
SPONSOR = re.compile(r"visa sponsorship|sponsor|relocation package|relocation support|work permit", re.I)
NO_SPONSOR = re.compile(r"(no|not|without|unable to|cannot|can't|won't|don't)\s+(\w+\s+){0,3}(visa )?sponsor|must (already )?(have|hold) (the )?(right|authori[sz]ation|permit)", re.I)
HYBRID = re.compile(r"hybrid|hibrit|remote|uzaktan", re.I)
TR_OK_LOC = re.compile(r"worldwide|anywhere|global|europe|emea|european union|türkiye|turkey|turkiye|\beu\b", re.I)
US_ONLY = re.compile(r"united states|\bus only\b|usa only|u\.s\. only|canada", re.I)
HARD = ("USD", "EUR", "GBP", "CHF")


def norm(s):
    return re.sub(r"[^a-z0-9çğıöşü]+", " ", str(s or "").lower().replace("İ", "i")).strip()


def canon_url(u):
    parts=urllib.parse.urlsplit(str(u or ""))
    query=urllib.parse.urlencode([(k,v) for k,v in urllib.parse.parse_qsl(parts.query) if k.lower() in {"jk","vjk","gh_jid","id","jobid","job_id","currentjobid"}])
    return urllib.parse.urlunsplit((parts.scheme,parts.netloc,parts.path.rstrip("/"),query,""))


def filter_job(title, desc, section, loc_text=""):
    """Return (None, tags) if kept, else (reason, [])."""
    desc = desc or ""
    if SENIOR.search(title):
        return "kıdemli başlık", []
    if YEARS.search(desc):
        return "5+ yıl deneyim", []
    if section == "C" and LANG.search(desc):
        return "Almanca/Hollandaca zorunlu", []
    return None, []


def sponsor_tag(desc):
    if not desc:
        return None
    if NO_SPONSOR.search(desc) and not re.search(r"visa sponsorship (is )?(available|provided)|we sponsor", desc, re.I):
        return "VIZE-YOK"
    return "VIZE" if SPONSOR.search(desc) else None


def dedup_state(job_url, company, title, seen_urls, seen_ct, vault_urls, vault_lines):
    u, ct = canon_url(job_url), (norm(company), norm(title))
    if u in seen_urls or ct in seen_ct:
        return "seen"
    if u and u in vault_urls:
        return "vault"
    c, t = ct
    if c and t and any(c in l and t in l for l in vault_lines):
        return "vault"
    return None


def load_seen():
    urls, cts = set(), set()
    p = FEED / "seen.csv"
    if p.exists():
        for r in csv.DictReader(p.open(encoding="utf-8")):
            urls.add(r["url"]); cts.add((r["company"], r["title"]))
    return urls, cts


def load_vault():
    if not VAULT_TABLE.exists():
        return set(), []
    text = VAULT_TABLE.read_text(encoding="utf-8")
    urls = {canon_url(u) for u in re.findall(r"https?://[^\s,|)>\]]+", text)}
    return urls, [norm(l) for l in text.splitlines()]


def salary(r):
    lo, hi, cur, iv = r.get("min_amount"), r.get("max_amount"), r.get("currency"), r.get("interval")
    if not (lo == lo and lo) and not (hi == hi and hi):  # NaN-safe
        return ""
    f = lambda x: "" if x != x or x is None else f"{x:g}"  # NaN-safe
    return f"{f(lo)}-{f(hi)} {cur or ''}/{iv or ''}".strip()


def build_queries(sections):
    q = []
    if "A" in sections:
        for term in A_TERMS:
            for loc, only_hybrid in A_LOCS:
                q.append(dict(sec="A", term=term, loc=loc, sites=["linkedin", "indeed"], ci="turkey", n=RESULTS, hybrid=only_hybrid, desc=False))
    if "A" in sections:
        for term in A2_TERMS:
            for loc, only_hybrid in A2_LOCS:
                q.append(dict(sec="A", term=term, loc=loc, sites=["linkedin", "indeed"], ci="turkey", n=RESULTS, hybrid=only_hybrid, desc=only_hybrid))  # desc only where the hybrid check needs it: 1 extra request per job got LinkedIn to 429
    if "B" in sections:
        for term in B_TERMS:
            for loc in B_LOCS:
                q.append(dict(sec="B", term=f"{term} remote", loc=loc, sites=["linkedin"], ci="usa", n=RESULTS, hybrid=False, desc=False))
    if "C" in sections:
        for term in C_TERMS:
            for loc, ci in C_COUNTRIES:
                q.append(dict(sec="C", term=term, loc=loc, sites=["linkedin", "indeed"], ci=ci, n=C_RESULTS, hybrid=False, desc=True))
    return q


def run(hours, sections, max_queries):
    from jobspy import scrape_jobs
    FEED.mkdir(exist_ok=True)
    seen_urls, seen_ct = load_seen()
    vault_urls, vault_lines = load_vault()
    stats = dict(queries=0, raw=0, elim={}, dup_seen=0, dup_vault=0, errors=[])
    kept, run_keys = [], set()
    queries = build_queries(sections)[:max_queries]
    try:
        for i, q in enumerate(queries, 1):
            stats["queries"] += 1
            label = f"{q['sec']} | {q['term']} | {q['loc']}"
            try:
                kw = dict(site_name=q["sites"], search_term=q["term"], location=q["loc"], results_wanted=q["n"],
                          hours_old=hours, country_indeed=q["ci"], verbose=0)
                if q["desc"]:
                    kw["fetch_description"] = True
                df = scrape_jobs(**kw)
            except Exception as e:
                stats["errors"].append(f"{label}: {type(e).__name__}: {str(e)[:120]}")
                print(f"[{i}/{len(queries)}] ERR {label}", flush=True); time.sleep(PAUSE); continue
            for site, err in df.attrs.get("errors", {}).items():
                stats["errors"].append(f"{label} [{site}]: {str(err)[:120]}")
            print(f"[{i}/{len(queries)}] {len(df)} {label}", flush=True)
            for r in df.to_dict("records"):
                stats["raw"] += 1
                title, comp, desc, url = str(r.get("title") or ""), str(r.get("company") or ""), str(r.get("description") or ""), r.get("job_url")
                loc = str(r.get("location") or "")
                is_remote = bool(r.get("is_remote"))
                reason, _ = filter_job(title, desc, q["sec"], loc)
                if not reason and q["sec"] == "B" and not (is_remote or HYBRID.search(title + " " + loc)):
                    reason = "remote değil"
                if not reason and q["sec"] == "B" and US_ONLY.search(loc) and not TR_OK_LOC.search(loc):
                    reason = "ABD/Kanada ile sınırlı"
                if not reason and q["hybrid"] and not (is_remote or HYBRID.search(title + " " + loc + " " + desc)):
                    reason = "yerinde (hibrit/remote değil)"
                if reason:
                    stats["elim"][reason] = stats["elim"].get(reason, 0) + 1
                    continue
                d = dedup_state(url, comp, title, seen_urls, seen_ct, vault_urls, vault_lines)
                key = (norm(comp), norm(title))
                if d == "seen" or key in run_keys or canon_url(url) in run_keys:
                    stats["dup_seen"] += 1; continue
                if d == "vault":
                    stats["dup_vault"] += 1; continue
                run_keys.add(key); run_keys.add(canon_url(url))
                tags = []
                sp = sponsor_tag(desc) if q["sec"] == "C" else None
                if sp:
                    tags.append(sp)
                if KODTEST.search(desc):
                    tags.append("KODTEST")
                if r.get("currency") in HARD:
                    tags.append("USD/EUR")
                if q["sec"] == "B" and (TR_OK_LOC.search(loc) or q["loc"] in ("Worldwide", "Turkey")) and not US_ONLY.search(loc):
                    tags.append("TR-ok")
                kept.append(dict(section=q["sec"] + ("-sponsorsuz" if q["sec"] == "C" and sp != "VIZE" else ""), title=title, company=comp, location=loc,
                                 remote="evet" if is_remote else "hayır", salary=salary(r), date=str(r.get("date_posted") or ""),
                                 url=url, tags=" ".join(f"[{t}]" for t in tags), site=r.get("site")))
            time.sleep(PAUSE)
        if "E" in sections:  # Himalayas + ATS: same filter/dedup as above; source errors go to stats["errors"] (per source, run continues)
            try:
                for r in extra_jobs(stats["errors"]):
                    stats["raw"] += 1
                    title, comp, desc, url, loc = r["title"], r["company"], r["desc"], r["url"], r["location"]
                    tag = r.get("tag") or ats_loc_tag(loc, r["remote"], desc)
                    reason = filter_job(title, desc, "E", loc)[0]
                    if not reason and not r.get("skip_loc") and not ROLE.search(title):
                        reason = "rol uygun değil"
                    if not reason and not tag:
                        reason = "konum uygun değil"
                    if reason:
                        stats["elim"][reason] = stats["elim"].get(reason, 0) + 1; continue
                    d = dedup_state(url, comp, title, seen_urls, seen_ct, vault_urls, vault_lines)
                    key = (norm(comp), norm(title))
                    if d == "seen" or key in run_keys or canon_url(url) in run_keys:
                        stats["dup_seen"] += 1; continue
                    if d == "vault":
                        stats["dup_vault"] += 1; continue
                    run_keys.add(key); run_keys.add(canon_url(url))
                    tags = [tag] + (["KODTEST"] if KODTEST.search(desc) else [])
                    kept.append(dict(section="E", title=title, company=comp, location=loc, remote="evet" if r["remote"] else "hayır", salary=r["salary"],
                                     date=r["date"], url=url, tags=" ".join(f"[{t}]" for t in tags), site=r["site"]))
            except Exception as e:  # last guard (e.g. KeyboardInterrupt excluded)
                stats["errors"].append(f"E | beklenmeyen: {type(e).__name__}: {str(e)[:120]}")
    finally:  # write what we have even if the run is interrupted (an hour of scraping)
        write_outputs(kept, stats, hours, sections)
        with (FEED / "seen.csv").open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if f.tell() == 0:
                w.writerow(["url", "company", "title", "first_seen"])
            for k in kept:
                w.writerow([canon_url(k["url"]), cell(norm(k["company"])), cell(norm(k["title"])), date.today().isoformat()])
    return kept, stats


def line(k):
    sal = f" · {k['salary']}" if k["salary"] else ""
    return f"- {k['title']} · {k['company']} · {k['location']} · remote: {k['remote']}{sal} · {k['date']} · {k['url']} {k['tags']}".rstrip()


def stamp():
    # time in the name: a second run the same day must not overwrite the first (its jobs are already in seen.csv)
    return datetime.now().strftime("%Y-%m-%d-%H%M%S")


def cell(x):
    return "'"+str(x) if str(x).lstrip().startswith(("=","+","-","@")) else x

def write_outputs(kept, stats, hours, sections):
    day = stamp()
    by = lambda s: [k for k in kept if k["section"] == s]
    out = [f"# İlan akışı {day} (son {hours} saat)", "",
           f"> Sorgu: {stats['queries']} · ham sonuç: {stats['raw']} · yeni: {len(kept)} · daha önce görülen: {stats['dup_seen']} · İş Başvuruları'nda zaten olan: {stats['dup_vault']}",
           f"> Elenen: " + (", ".join(f"{v} {k}" for k, v in stats["elim"].items()) or "yok"),
           f"> Hata veren sorgu: {len(stats['errors'])}" + ("".join(f"\n>   - {e}" for e in stats["errors"])),
           "> Not: anahtar kelime eşleşmesi kaba, yanlış pozitif/negatif olur; başvurmadan ilanı oku. Başvuru yapılmadı.", ""]
    for sec, name in (("A", "A) Türkiye yerinde/hibrit"), ("B", "B) Remote, Türkiye'den çalışılabilir"), ("C", "C) Vize / relocation (Avrupa)"), ("E", "E) Ek kaynaklar: Himalayas + ATS panoları (Greenhouse/Lever/Ashby/Workable)")):
        if sec not in sections:
            continue
        main = by(sec)
        out += [f"## {name} ({len(main)})", ""] + [line(k) for k in main] + [""]
        if sec == "C":
            extra = by("C-sponsorsuz")
            out += [f"### C) sponsor belirtilmemiş ({len(extra)})", ""] + [line(k) for k in extra] + [""]
    (FEED / f"{day}.md").write_text("\n".join(out), encoding="utf-8")
    print(FEED / f"{day}.md")
    cols = ["section", "title", "company", "location", "remote", "salary", "date", "url", "tags", "site"]
    with (FEED / f"{day}.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows([{k:cell(v) for k,v in r.items()} for r in kept])


def selftest():
    assert filter_job("Senior Electrical Engineer", "", "A")[0] == "kıdemli başlık"
    assert filter_job("Head of Support", "", "A")[0] == "kıdemli başlık"
    assert filter_job("Junior Engineer", "", "A")[0] is None
    assert filter_job("Engineer", "We need 5+ years of experience", "A")[0] == "5+ yıl deneyim"
    assert filter_job("Engineer", "minimum 5 years in field", "A")[0] == "5+ yıl deneyim"
    assert filter_job("Engineer", "2+ years experience", "A")[0] is None
    assert filter_job("Engineer", "Fluent German required", "C")[0] == "Almanca/Hollandaca zorunlu"
    assert filter_job("Engineer", "Deutsch C1 erforderlich", "C")[0] == "Almanca/Hollandaca zorunlu"
    assert filter_job("Engineer", "Dutch required", "C")[0] == "Almanca/Hollandaca zorunlu"
    assert filter_job("Engineer", "Fluent German required", "A")[0] is None  # language filter is section C only
    assert sponsor_tag("We offer visa sponsorship and relocation support") == "VIZE"
    assert sponsor_tag("Work permit assistance") == "VIZE"
    assert sponsor_tag("We do not provide visa sponsorship") == "VIZE-YOK"
    assert sponsor_tag("Nice team, free coffee") is None
    assert canon_url("https://x.com/jobs/view/12?trk=a") == "https://x.com/jobs/view/12"
    assert filter_job("Gömülü Yazılımlar Grup Lideri", "", "A")[0] == "kıdemli başlık"
    vl = [norm("| aday | ? | Acme GmbH | Field Service Engineer | link |")]
    assert dedup_state("https://n.com/1", "Acme GmbH", "Field Service Engineer", set(), set(), set(), vl) == "vault"
    assert dedup_state("https://n.com/1?x=1", "B", "T", {"https://n.com/1"}, set(), set(), []) == "seen"
    assert dedup_state("https://n.com/2", "B", "T", set(), {("b", "t")}, set(), []) == "seen"
    assert dedup_state("https://n.com/3", "B", "T", set(), set(), {"https://n.com/3"}, []) == "vault"
    assert dedup_state("https://n.com/4", "New Co", "Role", set(), set(), set(), vl) is None
    assert KODTEST.search("Live coding round on HackerRank") and not KODTEST.search("team spirit")
    assert himalayas_ok(dict(locationRestrictions=["Germany"], seniority=["Mid-level"])) == "konum kısıtı (TR yok)"
    assert himalayas_ok(dict(locationRestrictions=["Turkey", "Germany"], seniority=["Entry-level"])) is None
    assert himalayas_ok(dict(locationRestrictions=[], seniority=["Senior"])) == "kıdemli seviye"
    assert himalayas_ok(dict(locationRestrictions=[], seniority=["Senior", "Mid-level"])) is None
    assert himalayas_ok(dict(expiryDate=1, locationRestrictions=[], seniority=[])) == "süresi geçmiş"
    assert ats_loc_tag("Istanbul / Maslak", False, "") == "TR"
    assert ats_loc_tag("Remote - EMEA", True, "") == "TR-ok" and ats_loc_tag("Remote", True, "") == "TR-ok"
    assert ats_loc_tag("Remote - US", True, "") is None and ats_loc_tag("Remote, Canada", True, "") is None
    assert ats_loc_tag("Berlin, Germany", False, "visa sponsorship available") == "VIZE" and ats_loc_tag("Berlin, Germany", False, "") is None
    assert ats_loc_tag("New York", False, "") is None
    assert recent("2000-01-01T00:00:00Z") is False and recent(None) is True and recent(time.time() * 1000) is True
    assert strip_html("&lt;p&gt;Hi &amp;amp; bye&lt;/p&gt;") == "Hi & bye"
    assert ROLE.search("Solutions Engineer") and not ROLE.search("Accounting Professionals (Sales & Collection)")
    assert len(build_queries("ABC")) == 35 + 96 + 40 + 49
    print("selftest OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=int, default=48)
    ap.add_argument("--sections", default="ABCE")
    ap.add_argument("--max-queries", type=int, default=10**6)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    kept, st = run(a.hours, a.sections.upper(), a.max_queries)
    print(f"yeni {len(kept)} | ham {st['raw']} | elenen {st['elim']} | hata {len(st['errors'])}")
