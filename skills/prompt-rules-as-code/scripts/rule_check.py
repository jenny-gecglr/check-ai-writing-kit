#!/usr/bin/env python3
"""Keep a rules file (your prompt) and its Python checks in step.

Usage:
  python rule_check.py matrix RULES                 rule matrix: missing / extra / mismatch
  python rule_check.py check RULES DRAFT            run the measurable rules on a draft
  python rule_check.py candidates RULES CANDIDATES  optional coverage gate

A rule is one line in the rules file:
  - [R01] (check) Subject line is at most 60 characters.
  - [R07] (review) The tone is plain and factual.
(check) means a script can measure it. (review) means a reader has to judge it.

Each check below declares the values it enforces. The matrix compares them with
the numbers and the "quoted words" in the rule text, so a changed limit cannot
stay behind in only one of the two files.

Exit codes: 0 clean, 1 findings, 2 input error. "check" also returns 2 when the
matrix is not clean, because a tool that lags behind the rules can pass a bad draft.
"""
import re
import sys

RULE_RE = re.compile(r"^\s*(?:[-*]\s*)?\[(R\d+)\]\s*\((check|review)\)\s*(\S.*?)\s*$")
LOOSE_RE = re.compile(r"^\s*(?:[-*]\s*)?\[R\d+\]")
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?")
QUOTED_RE = re.compile(r'"([^"]+)"')
WORD_RE = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")

CHECKS = {}


def check(code, numbers=(), words=()):
    """Register a check for rule `code` together with the values it enforces."""
    def register(func):
        CHECKS[code] = {"func": func, "numbers": numbers, "words": words}
        return func
    return register


def split_draft(text):
    """First non-empty line is the subject, the rest is the body."""
    lines = text.strip().split("\n")
    return lines[0].strip(), "\n".join(lines[1:]).strip()


def paragraphs(body):
    return [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]


def sentences(body):
    out = []
    for para in paragraphs(body):
        out += [s for s in re.split(r"(?<=[.!?])\s+", para) if WORD_RE.search(s)]
    return out


# --- checks: one per (check) rule. Edit these together with your rules file. ---

@check("R01", numbers=(60,))
def subject_length(text):
    subject, _ = split_draft(text)
    if len(subject) > 60:
        return "subject is %d characters" % len(subject)


@check("R02", numbers=(30, 200))
def body_words(text):
    count = len(WORD_RE.findall(split_draft(text)[1]))
    if not 30 <= count <= 200:
        return "body is %d words" % count


@check("R03", numbers=(25,))
def sentence_length(text):
    long = [len(WORD_RE.findall(s)) for s in sentences(split_draft(text)[1])]
    long = [n for n in long if n > 25]
    if long:
        return "%d sentence(s) too long, longest %d words" % (len(long), max(long))


@check("R04", numbers=(4,))
def paragraph_sentences(text):
    worst = max((len(sentences(p)) for p in paragraphs(split_draft(text)[1])), default=0)
    if worst > 4:
        return "a paragraph has %d sentences" % worst


@check("R05")
def no_exclamation(text):
    if "!" in text:
        return "%d exclamation mark(s)" % text.count("!")


BANNED = ("revolutionary", "game-changing", "seamless")


@check("R06", words=BANNED)
def banned_words(text):
    found = [w for w in BANNED if re.search(r"(?i)\b%s\b" % re.escape(w), text)]
    if found:
        return "banned: " + ", ".join(found)


# --- matrix, runner, coverage gate ---

def read_rules(text):
    """Return ({code: (kind, text)}, [problem, ...])."""
    rules, problems = {}, []
    for number, line in enumerate(text.split("\n"), 1):
        match = RULE_RE.match(line)
        if not match:
            if LOOSE_RE.match(line):
                problems.append("line %d: rule id without (check) or (review) and a text" % number)
            continue
        code, kind, body = match.groups()
        if code in rules:
            problems.append("line %d: %s is defined twice" % (number, code))
        rules[code] = (kind, body)
    if not rules:
        problems.append("no rules found")
    return rules, problems


def matrix(rules_text, checks=None):
    """Return (rows, problems). A row is (code, kind, function name, status)."""
    checks = CHECKS if checks is None else checks
    rules, problems = read_rules(rules_text)
    rows = []
    for code in sorted(set(rules) | set(checks)):
        kind, body = rules.get(code, ("-", ""))
        entry = checks.get(code)
        name = entry["func"].__name__ if entry else "-"
        status = "ok"
        if kind == "-":
            status = "EXTRA: check without a rule"
        elif kind == "review":
            status = "reviewer item" if not entry else "MISMATCH: marked (review) but has a check"
        elif not entry:
            status = "MISSING: no check"
        else:
            in_rule = sorted(float(n) for n in NUMBER_RE.findall(re.sub(r"\bR\d+\b", "", body)))
            in_code = sorted(float(n) for n in entry["numbers"])
            words_rule = sorted(w.lower() for w in QUOTED_RE.findall(body))
            words_code = sorted(w.lower() for w in entry["words"])
            if in_rule != in_code:
                status = "MISMATCH: numbers in rule %s, in check %s" % (
                    ["%g" % n for n in in_rule], ["%g" % n for n in in_code])
            elif words_rule != words_code:
                status = "MISMATCH: quoted words in rule %s, in check %s" % (words_rule, words_code)
        rows.append((code, kind, name, status))
        if status.split(":")[0] in ("EXTRA", "MISSING", "MISMATCH"):
            problems.append("%s %s" % (code, status))
    return rows, problems


def run_checks(draft, checks=None):
    """Return {code: message or None}."""
    checks = CHECKS if checks is None else checks
    return {code: checks[code]["func"](draft) for code in sorted(checks)}


def coverage(rules_text, candidates_text):
    """Accepted candidates must be a rule in the rules file; rejected ones must not.

    Candidates are table rows: | R01 | yes | note |   (decision: yes or no)
    """
    rules, problems = read_rules(rules_text)
    seen = set()
    for line in candidates_text.split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") and re.match(r"\s*R\d+\s*\|", line):
            problems.append("%s row must start with |" % cells[0])
            continue
        if not line.strip().startswith("|") or cells[0].lower() == "id":
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        code = cells[0]
        decision = cells[1].lower() if len(cells) > 1 else ""
        if code in seen:
            problems.append("%s listed twice" % code)
        seen.add(code)
        if decision not in ("yes", "no"):
            problems.append("%s has no yes/no answer" % code)
        elif decision == "yes" and code not in rules:
            problems.append("%s accepted but not in the rules file" % code)
        elif decision == "no" and code in rules:
            problems.append("%s rejected but present in the rules file" % code)
    if not seen:
        problems.append("no candidates found")
    problems += ["%s is in the rules file but was never asked" % c for c in sorted(set(rules) - seen)]
    return problems


def read(path):
    with open(path, encoding="utf-8-sig") as handle:
        return handle.read()


def main(argv):
    if argv and argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if not argv or argv[0] not in ("matrix", "check", "candidates") or len(argv) != (2 if argv[0] == "matrix" else 3):
        print(__doc__)
        return 2
    try:
        texts = [read(p) for p in argv[1:]]
    except (OSError, UnicodeError) as error:
        print("cannot read input: %s" % error)
        return 2
    if argv[0] == "candidates":
        problems = coverage(*texts)
        for problem in problems:
            print("- " + problem)
        print("COVERAGE %s" % ("OK" if not problems else "FAIL (%d)" % len(problems)))
        return 1 if problems else 0
    rows, problems = matrix(texts[0])
    if argv[0] == "matrix":
        print("rule | kind | check | status")
        for row in rows:
            print(" | ".join(row))
        for problem in problems:
            print("- " + problem)
        print("MATRIX %s" % ("OK" if not problems else "FAIL (%d)" % len(problems)))
        return 1 if problems else 0
    if problems:
        for problem in problems:
            print("- " + problem)
        print("NOT CHECKED: fix the rule matrix first")
        return 2
    if not texts[1].strip():
        print("the draft is empty")
        return 2
    results = run_checks(texts[1])
    for code, message in results.items():
        print("%s FAIL %s" % (code, message) if message else "%s pass" % code)
    review = [code for code, _, _, status in rows if status == "reviewer item"]
    failed = sum(1 for m in results.values() if m)
    print("RESULT %s: %d/%d measurable rules passed" % ("FAIL" if failed else "PASS", len(results) - failed, len(results)))
    print("Still to be read by a person: %s" % (", ".join(review) or "none"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
