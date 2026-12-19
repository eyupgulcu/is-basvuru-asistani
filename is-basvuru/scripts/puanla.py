import argparse, csv, re
AI_RX = r"\b(ai|yapay zeka|llm|genai|gen ai|machine learning|ml|prompt|data scien\w*)\b|ai automation|intelligent automation|workflow automation|n8n|evaluator|annotator|ai trainer|rater"
SW_RX = r"software|yazılım|developer|geliştirici|full ?stack|next\.?js|react|frontend|backend|programmer|erp|e-fatura|entegrasyon|integration|solutions engineer|forward deployed"
ENG_RX = r"elektrik|elektronik|electrical|electronics|embedded|gömülü|donanım|hardware|\brf\b|güç|power|enerji|energy|test|doğrulama|verification|validation|plc|scada|pano|panel|kontrol|control|aviyonik|avionics|field service|saha|devreye alma|commissioning|mühendis|engineer"

# shared hard negatives (any track)
NEG = [
    (r"teknisyen|tekniker|technician|operatör|operator|usta|ressam|draftsman", -4),
    (r"yönetici|müdür|manager|şef\b|lider", -3),
    (r"stajyer|intern\b|internship|staj\b", -4),
    (r"secret|clearance|architect|principal|government services", -8),
    (r"satış temsilcisi|sales representative|account executive|telesales|satış mühendisi|sales engineer", -2),
]
# engineering: no "junior" needed; reward core EEM fit, strong employers, location
ENG_DOMAIN = r"elektrik|elektronik|electrical|electronics|embedded|gömülü|donanım|hardware|\brf\b|güç elektroni|power electronic|aviyonik|avionics"
ENG_PLUS = r"test|doğrulama|verification|validation|plc|scada|pano|panel|otomasyon|automation|kontrol|control|enerji|energy|devreye|commissioning|field service|saha"
STRONG_EMPLOYERS = r"aselsan|roketsan|tusaş|tai\b|tei\b|baykar|havelsan|stm\b|fnss|siemens|abb|schneider|bosch|eaton|hitachi|ge |general electric|nxp|infineon|danfoss|helsing|alstom|tüv|türk telekom|turkcell|arçelik|vestel|ford otosan|tofaş|enerjisa|nvidia|texas instruments|st microelectronics|stmicro"
ENG_SENIORISH = r"\b(ii|iii)\b|uzman|specialist|sorumlu|şefi|lead|kıdemli|experienced|deneyimli"


def track(title):
    t = title.lower()
    if re.search(AI_RX, t) or (re.search(SW_RX, t) and not re.search(ENG_DOMAIN, t)):
        return "AI/yazılım"
    if re.search(ENG_RX, t):
        return "Mühendislik"
    return "Diğer"


def score(row, city):
    t = (row.get("title") or "").lower()
    comp = (row.get("company") or "").lower()
    loc = (row.get("location") or "").lower().replace("̇", "")  # "İ".lower() leaves a combining dot
    tags = row.get("tags") or ""
    sec = row.get("section")
    tr = track(t)
    s = sum(p for pat, p in NEG if re.search(pat, t))
    if tr == "AI/yazılım":
        s += 4 if re.search(AI_RX, t) else 0
        s += 1 if re.search(SW_RX, t) else 0
        s += 1 if re.search(r"junior|graduate|new grad|yeni mezun|entry|trainee|early career", t) else 0
        s += 1 if sec == "B" or "USD" in tags or "EUR" in tags else 0
    elif tr == "Mühendislik":
        s += 3 if re.search(ENG_DOMAIN, t) else 1
        s += 1 if re.search(ENG_PLUS, t) else 0
        s += 1 if re.search(STRONG_EMPLOYERS, comp + " " + t) else 0
        s += 1 if re.search(r"junior|graduate|new grad|yeni mezun|trainee|early career|mt\b|genç", t) else 0
        s -= 1 if re.search(ENG_SENIORISH, t) else 0
    elif sec == "B":
        s += 4
        s += 1 if re.search(r"junior|graduate|entry|trainee|associate", t) else 0
    if sec == "A":
        s += 1 if city.lower().replace("̇","") in loc else (0.5 if re.search(r"istanbul|izmir|antalya|eskişehir|eskisehir|bursa|kocaeli", loc) else 0)
    if sec == "C":
        s += 2 if "VIZE" in tags else -1
    if "KODTEST" in tags:
        s -= 1
    return tr, max(1.0, min(5.0, round(1 + s * 0.6, 1)))



if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("input")
    cli.add_argument("output")
    cli.add_argument("--sehir", required=True)
    args = cli.parse_args()
    if not args.sehir.strip():
        cli.error("Şehir gerekli")
    items = {}
    with open(args.input, encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        fields = "section title company location tags url".split()
        if not set(fields).issubset(rows.fieldnames or []):
            cli.error("Gerekli alanlar " + ", ".join(fields))
        for row in rows:
            r = {k: (row.get(k) or "").strip() for k in fields}
            if not r["url"].startswith(("https://","http://")) or not r["title"]:
                cli.error(f"Başlık veya URL geçersiz, satır {rows.line_num}")
            key = r["url"].split("#")[0].rstrip("/")
            if key in items:
                continue
            r["track"], r["score"] = score(r, args.sehir.strip())
            for k in fields:
                if r[k].startswith(("=", "+", "-", "@")):
                    r[k] = "'" + r[k]
            items[key] = r
    with open(args.output, "x", encoding="utf-8-sig", newline="") as f:
        out = csv.DictWriter(f, fieldnames=["score", "track"] + fields)
        out.writeheader()
        out.writerows(sorted(items.values(), key=lambda x: -x["score"]))
    print(len(items), "benzersiz bağlantı")
