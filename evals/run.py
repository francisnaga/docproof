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
    right = wrong = missed = passed = total = errors = 0
    for path in sorted(CASES.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        expected = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        for _ in range(trials):
            try:
                result = extract(text, engine)
            except Exception as error:  # one bad request must not lose the whole run
                errors += 1
                print(f"ERROR {path.stem}: {type(error).__name__}", flush=True)
                continue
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
            print(f"{'PASS' if not problems else 'FAIL'} {path.stem}", flush=True)
            for problem in problems:
                print(f"     {problem}")
    precision = right / (right + wrong) if right + wrong else float(not errors)
    recall = right / (right + missed) if right + missed else 1.0
    print(f"\nengine={engine}  cases passed={passed}/{total}  precision={precision:.0%}  recall={recall:.0%}  errors={errors}")
    if errors:
        print("Incomplete run: do not report these figures.")
    return (precision if not errors else -1.0), recall


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", default="rules", choices=["rules", "gemini", "agent"])
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--min-precision", type=float, default=0.0)
    args = parser.parse_args()
    precision, _ = run(args.engine, args.trials)
    raise SystemExit(precision < args.min_precision)
