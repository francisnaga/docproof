"""Score an extractor: python -m evals.run [--engine gemini] [--trials 3] [--min-precision 0.9]"""
import argparse
import json
from pathlib import Path

from docproof.core import MANY, SINGLE, extract

CASES = Path(__file__).parent / "cases"


def values(result, field):
    found = result[field]
    if found == "not found":
        return set()
    items = found if isinstance(found, list) else [found]
    return {" ".join(i["value"].split()).lower() for i in items}


def run(engine="rules", trials=1):
    right = wrong = missed = passed = total = 0
    for path in sorted(CASES.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        expected = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        for _ in range(trials):
            result = extract(text, engine)
            problems = []
            for field in SINGLE + MANY:
                got = values(result, field)
                want = {v.lower() for v in expected[field]}
                right += len(got & want)
                wrong += len(got - want)
                missed += len(want - got)
                if got != want:
                    problems.append(f"{field}: extra={sorted(got - want)} missing={sorted(want - got)}")
            total += 1
            passed += not problems
            print(f"{'PASS' if not problems else 'FAIL'} {path.stem}")
            for problem in problems:
                print(f"     {problem}")
    precision = right / (right + wrong) if right + wrong else 1.0
    recall = right / (right + missed) if right + missed else 1.0
    print(f"\nengine={engine}  cases passed={passed}/{total}  precision={precision:.0%}  recall={recall:.0%}")
    return precision, recall


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="rules", choices=["rules", "gemini", "agent"])
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--min-precision", type=float, default=0.0)
    args = parser.parse_args()
    precision, _ = run(args.engine, args.trials)
    raise SystemExit(precision < args.min_precision)
