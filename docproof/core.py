"""Extraction and verification.

An extractor (rules or an LLM) only *proposes* facts. verify() decides which
ones are kept: a fact survives only if its quote is really in the document
and the quote supports the value.
"""
import re
from datetime import date

SINGLE = ("suit_number", "court")
MANY = ("parties", "dates", "amounts")
MAX_CHARS = 50_000

MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october "
    "november december".split(), 1)}
_MONTH = "|".join(MONTHS)
DATE_RE = re.compile(
    rf"\b(?:(?P<d>\d{{1,2}})(?:st|nd|rd|th)?(?:\s+day\s+of)?\s+(?P<m>{_MONTH}),?\s+(?P<y>\d{{4}})"
    rf"|(?P<m2>{_MONTH})\s+(?P<d2>\d{{1,2}})(?:st|nd|rd|th)?,?\s+(?P<y2>\d{{4}})"
    rf"|(?P<d3>\d{{1,2}})/(?P<m3>\d{{1,2}})/(?P<y3>\d{{4}}|\d{{2}}))\b", re.I)
# the lookahead refuses half-read figures such as "N2.5 million"
AMOUNT_RE = re.compile(r"(?:₦|\bNGN\s?|\bN(?=\d))\s?(\d[\d,]*+(?:\.\d{2})?+)(?!\.?\d|\s?(?:million|billion|thousand|[mk]\b))", re.I)
SMALL = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
SMALL.update({w: i * 10 for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
SCALES = {"thousand": 10**3, "million": 10**6, "billion": 10**9}
_NUMBER = "|".join(sorted([*SMALL, *SCALES, "hundred"], key=len, reverse=True))
WORDS_RE = re.compile(rf"\b((?:(?:{_NUMBER}|and)\b[\s,-]*)+)naira\b", re.I)
TITLE_RE = re.compile(r"^(?:(?:mr|mrs|ms|miss|dr)\b\.?\s*)+", re.I)
# "SC.22/2002", "SC 200/1986", "CA/K/119/2014", "W/145/2025"
_REF = r"(?:(?:SC|CA)(?:\.[ \t]?|[ \t])[A-Z0-9]+(?:/[A-Z0-9]+)*/[A-Z0-9]+|[A-Z0-9]+(?:/[A-Z0-9]+)+)"
# either after a label, or an appeal-court number alone on its line
SUIT_RE = re.compile(
    rf"(?:\b(?:SUIT|CHARGE|APPEAL)[ \t]+(?:NO|NUMBER)\b\.?[ \t]*:?[ \t]*({_REF})"
    r"|^[ \t]*((?:SC|CA)(?:\.[ \t]?|[ \t]|/)(?:[A-Z]{1,3}/)?\d+[A-Z]?/(?:19|20)\d{2})[ \t]*$)", re.I | re.M)
# the court must end its line (or meet a comma), so running prose is not taken for a heading
COURT_RE = re.compile(
    r"^[ \t]*IN THE ((?:[A-Z]+ )*?(?:HIGH COURT|COURT OF APPEAL|MAGISTRATE COURT|SUPREME COURT)"
    r"(?: OF [A-Z]+(?: [A-Z]+)*?)?)[ \t]*(?=,|$)", re.M | re.I)
# name, leader dots and role may sit on one line or on three
PARTY_RE = re.compile(
    r"^[ \t]*([A-Z][A-Za-z.&' -]+?)\s*(?:\.{2,}|…+|-{3,})\s*"
    r"(?i:CLAIMANT|DEFENDANT|APPELLANT|RESPONDENT|APPLICANT)(?i:S)?\b", re.M)


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


def parse_dates(text: str) -> list[str]:
    """Every valid date in text, as YYYY-MM-DD. Numeric dates are day/month/year."""
    found = []
    for match in DATE_RE.finditer(text):
        day = match["d"] or match["d2"] or match["d3"]
        month = match["m"] or match["m2"]
        year = match["y"] or match["y2"] or match["y3"]
        number = MONTHS[month.lower()] if month else int(match["m3"])
        full = int(year)
        if len(year) == 2:  # "5/4/90": not later than this year, otherwise last century
            full += 2000 if full <= date.today().year % 100 else 1900
        try:
            found.append(date(full, number, int(day)).isoformat())
        except ValueError:
            continue
    return found


def _words_to_int(words: str) -> int:
    total = group = 0
    for word in re.findall(r"[a-z]+", words.lower()):
        if word == "hundred":
            group *= 100
        elif word in SCALES:
            total, group = total + group * SCALES[word], 0
        else:
            group += SMALL.get(word, 0)
    return total + group


def parse_amounts(text: str) -> list[str]:
    """Naira amounts written in figures or in words, as plain digit strings."""
    figures = [a.replace(",", "").removesuffix(".00") for a in AMOUNT_RE.findall(text)]
    words = [_words_to_int(w) for w in WORDS_RE.findall(text)]
    return figures + [str(n) for n in words if n]


def _supports(field: str, value: str, quote: str) -> bool:
    if field == "dates":
        return value in parse_dates(quote)
    if field == "amounts":
        return value in parse_amounts(quote)
    return _squash(value) in _squash(quote)


def propose_by_rules(text: str) -> dict:
    """Baseline extractor: regular expressions, no API key, no network."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    def facts(field, finder):
        return [{"value": v, "quote": line} for line in lines for v in finder(line)]

    return {
        "suit_number": facts("suit_number", lambda s: [a or b for a, b in SUIT_RE.findall(s)]),
        "court": facts("court", lambda s: [c.strip() for c in COURT_RE.findall(s)]),
        "parties": [{"value": m[1], "quote": m[0].strip()} for m in PARTY_RE.finditer(text)],
        "dates": facts("dates", parse_dates),
        "amounts": facts("amounts", parse_amounts),
    }


def verify(text: str, proposed: dict) -> dict:
    """Keep only supported facts. Everything dropped is listed under 'rejected'."""
    haystack = _squash(text)
    result, rejected = {}, []
    for field in SINGLE + MANY:
        kept, seen = [], set()
        items = proposed.get(field) or []
        for item in items if isinstance(items, list) else [items]:
            if not isinstance(item, dict):
                continue
            value = str(item.get("value") or "").strip()
            quote = str(item.get("quote") or "").strip()
            if field == "parties":
                value = TITLE_RE.sub("", value)
            elif field == "amounts":
                value = value.replace(",", "").removesuffix(".00")
            if value and quote and _squash(quote) in haystack and _supports(field, value, quote):
                if _squash(value) not in seen:
                    seen.add(_squash(value))
                    kept.append({"value": value, "quote": quote})
            elif value:
                rejected.append({"field": field, "value": value})
        if field in SINGLE:
            result[field] = kept[0] if kept else "not found"
        else:
            result[field] = kept or "not found"
    result["rejected"] = rejected
    return result


def extract(text: str, engine: str = "rules") -> dict:
    if not text.strip():
        raise ValueError("document is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"document is longer than {MAX_CHARS} characters")
    if engine == "rules":
        proposed = propose_by_rules(text)
    elif engine == "gemini":
        from .gemini import propose
        proposed = propose(text)
    elif engine == "agent":
        from .agent import run
        return run(text)
    else:
        raise ValueError("engine must be 'rules', 'gemini' or 'agent'")
    return verify(text, proposed)
