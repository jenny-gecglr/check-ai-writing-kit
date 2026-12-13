#!/usr/bin/env python3
"""Self test: builds a small labelled master and breaks every rule once on purpose."""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("production_copy", Path(__file__).with_name("production_copy.py"))
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

MASTER = """# Writer prompt

## Change history
Old things that the model must not see.

### Older still
More of them.

## Rules
RULE 1: Write short sentences [MEASURED 2026-01-01: 40 samples [run A]].
RULE 2: Keep the [OPENING LINE] placeholder. See [the DRAFT guide](guide.md).
RULE 3: Six sentences at most [NOTE: never break this].

```
[TODO keep me, I am code]
    indented    code
```
"""
CONFIG = {
    "cut_headings": ["Change history"],
    "patches": [{"find": "Six sentences at most [NOTE: never break this].",
                 "replace": "Six sentences at most. Never break this."}],
    "must_contain": ["RULE 1:", "RULE 3:"],
}


def main():
    total = passed = 0
    tmp = Path(tempfile.mkdtemp())

    def check(name, condition):
        nonlocal total, passed
        total += 1
        passed += bool(condition)
        if not condition:
            print(f"FAILED: {name}")

    def build(master=MASTER, **changes):
        config = {**P.DEFAULTS, **CONFIG, **changes}
        return P.build(master, config)

    text, report, problems = build()
    check(f"clean master builds without problems: {problems}", not problems)
    check("cut section and its subsection are gone", "Old things" not in text and "Older still" not in text)
    check("the next section survives", "## Rules" in text)
    check("nested note is removed whole", "RULE 1: Write short sentences.\n" in text and "run A" not in text)
    check("a label inside another word is kept", "[OPENING LINE]" in text)
    check("a Markdown link is kept", "[the DRAFT guide](guide.md)" in text)
    check("code block is untouched", "[TODO keep me, I am code]\n    indented    code" in text)
    check("patch keeps the rule hidden in a note", "Never break this." in text)

    def broken(name, expected, master=MASTER, **changes):
        _, _, found = build(master, **changes)
        check(name, any(expected in p for p in found))

    broken("missing heading", "heading to cut not found", cut_headings=["Nope"])
    broken("missing cut text", "text to cut not found", cut_text=["Nope"])
    broken("patch without a match", "matched 0 times", patches=[{"find": "Nope", "replace": ""}])
    broken("patch with two matches", "matched", patches=[{"find": "RULE", "replace": "R"}])
    broken("required text lost", "required text is missing", must_contain=["RULE 9:"])
    broken("forbidden text present", "forbidden text is present", forbid=["placeholder"])
    broken("unbalanced brackets", "unbalanced brackets", master=MASTER.replace("[MEASURED", "[[MEASURED"))
    broken("unclosed labelled note", "unbalanced brackets", master=MASTER + "RULE 4: end [TODO never closed\n")

    plain = "Intro\nFOR ME ONLY\nsecret\nRULES\nRULE 1: a\nRULE 3: b\nAPPENDIX\nold\n"
    text, _, found = build(plain, cut_headings=[], patches=[],
                           cut_between=[{"from": "FOR ME", "to": "RULES"}, {"from": "APPENDIX", "to": None}])
    check("plain-text sections are cut", text == "Intro\nRULES\nRULE 1: a\nRULE 3: b\n" and not found)
    broken("start of a cut not found", "line to cut from not found", cut_between=[{"from": "Nope", "to": None}])
    broken("end of a cut not found", "line to cut up to not found", cut_between=[{"from": "## Rules", "to": "Nope"}])

    long_note = MASTER.replace("RULE 2:", "[NOTE " + "x" * 200 + "] RULE 2:")
    check("a long removed note is listed", any("READ THESE" in line for line in build(long_note)[1]))

    def run(*args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return P.main([str(a) for a in args])

    master, cfg, out = tmp / "master.md", tmp / "cfg.json", tmp / "out.md"
    master.write_text(MASTER, encoding="utf-8")
    cfg.write_text(json.dumps(CONFIG), encoding="utf-8")
    check("--check fails when the copy is missing", run(master, out, "--config", cfg, "--check") == 1)
    check("the copy is written", run(master, out, "--config", cfg) == 0 and out.is_file())
    check("--check passes on a fresh copy", run(master, out, "--config", cfg, "--check") == 0)
    master.write_text(MASTER + "RULE 4: new.\n", encoding="utf-8")
    check("--check fails after the master changed", run(master, out, "--config", cfg, "--check") == 1)
    before = out.read_text(encoding="utf-8")
    cfg.write_text(json.dumps({**CONFIG, "must_contain": ["RULE 9:"]}), encoding="utf-8")
    check("a failed build writes nothing", run(master, out, "--config", cfg) == 1 and out.read_text(encoding="utf-8") == before)
    check("refuses to overwrite the master", run(master, master) == 2)
    cfg.write_text(json.dumps({"lables": []}), encoding="utf-8")
    check("unknown config key is exit 2", run(master, out, "--config", cfg) == 2)
    check("missing master is exit 2", run(tmp / "nope.md", out) == 2)

    print(f"SELFTEST {'OK' if passed == total else 'FAILED'} {passed}/{total}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
