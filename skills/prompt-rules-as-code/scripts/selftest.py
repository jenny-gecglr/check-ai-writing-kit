#!/usr/bin/env python3
"""Selftest for rule_check.py. Every check gets a draft that breaks it on purpose.

Run: python -I -X utf8 scripts/selftest.py      Exit 0 = all cases passed, 1 = failed.
All examples are made up. Writes only to a temporary folder.
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent / "examples"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("rule_check", str(HERE / "rule_check.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

if sys.argv[1:]:
    print(__doc__)
    sys.exit(0 if sys.argv[1] in ("-h", "--help") else 2)

CASES = []


def case(name, ok):
    CASES.append((name, bool(ok)))


def quiet(argv):
    with contextlib.redirect_stdout(io.StringIO()):
        return R.main(argv)


rules = R.read(EXAMPLES / "rules.md")
good = R.read(EXAMPLES / "draft_ok.txt")
bad = R.read(EXAMPLES / "draft_bad.txt")


def failed(draft):
    return {code for code, message in R.run_checks(draft).items() if message}


def with_body(body, subject="Short subject"):
    return subject + "\n\n" + body


filler = "The export page now keeps your last filter. " * 4
base = with_body(filler.strip() + "\n\n" + filler.strip())

# drafts
case("good example passes", not failed(good))
case("bad example fails all but the length rule", failed(bad) == set(R.CHECKS) - {"R02"})
case("base draft passes", not failed(base))
case("R01 long subject", failed(with_body(base.split("\n", 2)[2], "x" * 61)) == {"R01"})
case("R01 boundary 60 passes", not failed(with_body(base.split("\n", 2)[2], "x" * 60)))
case("R02 too short", failed(with_body("One small change.")) == {"R02"})
case("R02 too long", failed(with_body("\n\n".join([filler.strip()] * 7))) == {"R02"})
case("R03 long sentence", failed(base + "\n\n" + "word " * 26 + "end.") == {"R03"})
case("R04 five sentences", failed(base + "\n\nOne. Two. Three. Four. Five.") == {"R04"})
case("R05 exclamation", failed(base + "\n\nIt works!") == {"R05"})
case("R06 banned word", failed(base + "\n\nA Seamless update.") == {"R06"})
case("R06 part of a longer word passes", not failed(base + "\n\nIt is seamlessness."))

# matrix
case("example matrix is clean", not R.matrix(rules)[1])


def matrix_says(text, fragment, checks=None):
    return any(fragment in p for p in R.matrix(text, checks)[1])


case("rule without check is MISSING", matrix_says(rules + "\n- [R09] (check) At most 2 links.", "R09 MISSING"))
without_r05 = "\n".join(line for line in rules.split("\n") if "[R05]" not in line)
case("check without rule is EXTRA", matrix_says(without_r05, "R05 EXTRA"))
case("changed number is MISMATCH", matrix_says(rules.replace("at most 60", "at most 50"), "R01 MISMATCH"))
case("changed word list is MISMATCH", matrix_says(rules.replace('"seamless"', '"effortless"'), "R06 MISMATCH"))
case("review rule with a check is MISMATCH", matrix_says(rules.replace("[R01] (check)", "[R01] (review)"), "R01 MISMATCH"))
case("duplicate id is reported", matrix_says(rules + "\n- [R07] (review) Again.", "defined twice"))
case("untyped rule is reported", matrix_says(rules + "\n- [R10] No kind here.", "without (check)"))
case("empty rules file is reported", matrix_says("# nothing", "no rules found"))

# coverage gate
candidates = R.read(EXAMPLES / "candidates.md")
case("example candidates are covered", not R.coverage(rules, candidates))
case("accepted but absent", R.coverage(rules, candidates + "\n| R20 | yes | x |"))
case("rejected but present", R.coverage(rules, candidates.replace("| R08 | yes |", "| R08 | no |")))
case("rule never asked", R.coverage(rules + "\n- [R21] (review) New.", candidates))
case("unanswered candidate", R.coverage(rules, candidates.replace("| R08 | yes |", "| R08 | maybe |")))

# command line exit codes
with tempfile.TemporaryDirectory() as tmp:
    stale = Path(tmp) / "stale.md"
    stale.write_text(rules.replace("at most 60", "at most 50"), encoding="utf-8")
    empty = Path(tmp) / "empty.txt"
    empty.write_text("\n", encoding="utf-8")
    r, ok_path, bad_path = str(EXAMPLES / "rules.md"), str(EXAMPLES / "draft_ok.txt"), str(EXAMPLES / "draft_bad.txt")
    case("exit 0 on clean matrix", quiet(["matrix", r]) == 0)
    case("exit 1 on broken matrix", quiet(["matrix", str(stale)]) == 1)
    case("exit 0 on passing draft", quiet(["check", r, ok_path]) == 0)
    case("exit 1 on failing draft", quiet(["check", r, bad_path]) == 1)
    case("exit 2 when rules and checks differ", quiet(["check", str(stale), ok_path]) == 2)
    case("exit 2 on empty draft", quiet(["check", r, str(empty)]) == 2)
    case("exit 2 on missing file", quiet(["check", r, str(Path(tmp) / "none.txt")]) == 2)
    case("exit 2 on wrong arguments", quiet(["check", r]) == 2)
    case("--help exits 0", quiet(["--help"]) == 0)

passed = sum(ok for _, ok in CASES)
for name, ok in CASES:
    if not ok:
        print("FAIL: " + name)
print("SELFTEST %s %d/%d" % ("OK" if passed == len(CASES) else "FAIL", passed, len(CASES)))
sys.exit(0 if passed == len(CASES) else 1)
