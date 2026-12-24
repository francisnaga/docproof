"""Builds site/index.html. Demo results come from the real code: python site/build.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from docproof.core import extract  # noqa: E402

SAMPLES = [("Writ", "01_writ"), ("Appeal", "03_no_amount"), ("Planted figure", "10_injected_instruction")]


def samples():
    for label, name in SAMPLES:
        text = (ROOT / "evals" / "cases" / f"{name}.txt").read_text(encoding="utf-8")
        result = extract(text)
        result.pop("rejected")
        yield {"label": label, "text": text.strip(), "result": result}


data = json.dumps(list(samples())).replace("<", "\\u003c")
logo = (ROOT / "assets" / "logo-dark.svg").read_text(encoding="utf-8")
page = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
(ROOT / "site" / "index.html").write_text(page.replace("__LOGO__", logo).replace("__DATA__", data), encoding="utf-8")
(ROOT / "site" / "icon.svg").write_text((ROOT / "assets" / "icon.svg").read_text(encoding="utf-8"), encoding="utf-8")
