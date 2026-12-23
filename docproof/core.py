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
    rf"\b(?:(\d{{1,2}})(?:st|nd|rd|th)?(?:\s+day\s+of)?\s+({_MONTH}),?\s+(\d{{4}})"
    rf"|(\d{{1,2}})/(\d{{1,2}})/(\d{{4}}))\b", re.I)
AMOUNT_RE = re.compile(r"(?:₦|\bNGN\s?|\bN(?=\d))\s?(\d[\d,]*(?:\.\d{2})?)")
SUIT_RE = re.compile(r"\b(?:SUIT|CHARGE|APPEAL)\s+NO\.?\s*:?\s*([A-Z0-9]+(?:/[A-Z0-9]+)+)", re.I)
COURT_RE = re.compile(r"^\s*IN THE ((?:[A-Z]+ )*?(?:HIGH COURT|COURT OF APPEAL|MAGISTRATE COURT|SUPREME COURT)[A-Z ]*)", re.M)
PARTY_RE = re.compile(
    r"^\s*([A-Z][A-Za-z.&' -]+?)\s*(?:\.{2,}|…+|-{3,})\s*"
    r"(?:CLAIMANT|DEFENDANT|APPELLANT|RESPONDENT|APPLICANT)S?\b", re.M)


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


def parse_dates(text: str) -> list[str]:
    """Every valid date in text, as YYYY-MM-DD. Numeric dates are day/month/year."""
    found = []
    for d, month, y, d2, m2, y2 in DATE_RE.findall(text):
        try:
            value = date(int(y), MONTHS[month.lower()], int(d)) if d else date(int(y2), int(m2), int(d2))
        except ValueError:
            continue
        found.append(value.isoformat())
    return found


def parse_amounts(text: str) -> list[str]:
    return [a.replace(",", "").removesuffix(".00") for a in AMOUNT_RE.findall(text)]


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
        "suit_number": facts("suit_number", SUIT_RE.findall),
        "court": facts("court", lambda s: [c.strip() for c in COURT_RE.findall(s)]),
        "parties": facts("parties", PARTY_RE.findall),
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
