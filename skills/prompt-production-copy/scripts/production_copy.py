#!/usr/bin/env python3
"""Build a clean production copy of a labelled master prompt, so you only ever edit the master.

It (1) cuts the sections that are for you and not for the model, (2) removes [bracket notes] that
carry one of your labels, (3) applies your own find/replace patches for labels that hide a rule,
(4) checks the result and writes it.

Exit codes: 0 written (or, with --check, up to date), 1 a check failed (nothing is written),
2 input error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULTS = {
    "labels": ["NOTE", "TODO", "SOURCE", "DECISION", "MEASURED", "UNVERIFIED", "DRAFT", "OPEN QUESTION"],
    "cut_headings": [],      # first words of a Markdown heading (the # marks are optional)
    "cut_between": [],       # plain-text prompts: [{"from": "...", "to": "..."}], "to" null = end of file
    "cut_text": [],          # exact sentences to delete
    "patches": [],           # [{"find": "...", "replace": "..."}]
    "must_contain": [],      # lines of text the production copy may never lose
    "forbid": [],            # strings that may not appear in the production copy
    "long_note_chars": 150,  # removed notes longer than this are listed: they may hide a rule
}


class InputError(Exception):
    pass


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as e:
        raise InputError(f"cannot read {path}: {e}")


def load_config(path):
    config = json.loads(json.dumps(DEFAULTS))
    if path:
        try:
            user = json.loads(read(path))
        except ValueError as e:
            raise InputError(f"the config is not valid JSON: {e}")
        unknown = set(user) - set(config)
        if unknown:
            raise InputError(f"unknown config key: {', '.join(sorted(unknown))}")
        config.update(user)
    if not config["labels"] or not all(isinstance(x, str) and x.strip() for x in config["labels"]):
        raise InputError("'labels' needs at least one non-empty word")
    return config


def fenced_lines(lines):
    """Indexes of lines inside ``` code fences; they are never cut or cleaned."""
    inside, out = False, set()
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            out.add(i)
            inside = not inside
        elif inside:
            out.add(i)
    return out


def heading_level(line):
    match = re.match(r"(#{1,6})\s+", line)
    return len(match.group(1)) if match else 0


def cut_headings(text, wanted):
    """A section runs from its heading to the next Markdown heading of the same or a higher level."""
    missing, cut = [], []
    for name in wanted:
        lines = text.split("\n")
        fenced = fenced_lines(lines)
        start = next((i for i, l in enumerate(lines) if i not in fenced and heading_level(l)
                      and l.lstrip("# ").startswith(name.lstrip("# "))), None)
        if start is None:
            missing.append(name)
            continue
        level = heading_level(lines[start])
        end = start + 1
        while end < len(lines) and not (end not in fenced and 0 < heading_level(lines[end]) <= level):
            end += 1
        cut.append((lines[start].strip(), end - start))
        text = "\n".join(lines[:start] + lines[end:])
    return text, cut, missing


def cut_between(text, ranges):
    """Cut from the line that starts with 'from' up to, not including, the line that starts with 'to'."""
    problems, cut = [], []
    for item in ranges:
        try:
            first, last = item["from"], item["to"]
        except (TypeError, KeyError):
            raise InputError("every cut_between entry needs 'from' and 'to' (to may be null)")
        lines = text.split("\n")
        start = next((i for i, l in enumerate(lines) if first and l.startswith(first)), None)
        if start is None:
            problems.append(f"line to cut from not found: {first}")
            continue
        end = len(lines) if last is None else next(
            (i for i in range(start + 1, len(lines)) if lines[i].startswith(last)), None)
        if end is None:
            problems.append(f"line to cut up to not found: {last}")
            continue
        cut.append((lines[start].strip(), end - start))
        text = "\n".join(lines[:start] + lines[end:])
    return text, cut, problems


def label_pattern(labels):
    # whole words only, so the label OPEN does not catch [OPENING LINE]
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, labels)) + r")(?!\w)")


def bracket_groups(text):
    """Outermost [ ... ] spans; nested brackets stay inside their parent."""
    depth, start = 0, 0
    for i, char in enumerate(text):
        if char == "[":
            if not depth:
                start = i
            depth += 1
        elif char == "]" and depth:
            depth -= 1
            if not depth:
                yield start, i + 1


def split_fences(text):
    """(is_code, chunk) pieces that join back to the text."""
    lines = text.split("\n")
    fenced = fenced_lines(lines)
    pieces = []
    for i, line in enumerate(lines):
        code = i in fenced
        if pieces and pieces[-1][0] == code:
            pieces[-1][1].append(line)
        else:
            pieces.append((code, [line]))
    return [(code, "\n".join(chunk)) for code, chunk in pieces]


def remove_notes(text, labels):
    pattern = label_pattern(labels)
    removed, pieces = [], []
    for code, chunk in split_fences(text):
        if not code:
            out, last = "", 0
            for a, b in bracket_groups(chunk):
                group = chunk[a:b]
                # a Markdown link is not a note
                if not pattern.search(group) or chunk[b:b + 1] == "(":
                    continue
                out += chunk[last:a]
                if out.endswith(" ") and chunk[b:b + 1] in ("", " ", ".", ",", ";", ":", ")", "\n"):
                    out = out[:-1]
                removed.append(group)
                last = b
            chunk = out + chunk[last:]
        pieces.append(chunk)
    return "\n".join(pieces), removed


def tidy(text):
    pieces = []
    for code, chunk in split_fences(text):
        if not code:
            chunk = re.sub(r"[ \t]+(?=\n|$)", "", chunk)
            chunk = re.sub(r"(?<=\S) {2,}", " ", chunk)  # keeps indentation
            chunk = re.sub(r"\n{3,}", "\n\n", chunk)
        pieces.append(chunk)
    return "\n".join(pieces).strip("\n") + "\n"


def build(source, config):
    """Returns (production text, report lines, problems)."""
    problems = []
    text, cut, missing = cut_headings(source, config["cut_headings"])
    problems += [f"heading to cut not found: {m}" for m in missing]
    text, ranged, range_problems = cut_between(text, config["cut_between"])
    cut += ranged
    problems += range_problems
    for sentence in config["cut_text"]:
        if sentence not in text:
            problems.append(f"text to cut not found: {sentence[:80]}")
        text = text.replace(sentence, "")
    # patches run before the notes are removed, so they can match the note they rewrite
    patched = 0
    for patch in config["patches"]:
        try:
            find, replace = patch["find"], patch["replace"]
        except (TypeError, KeyError):
            raise InputError("every patch needs 'find' and 'replace'")
        count = text.count(find) if find else 0
        if count != 1:
            problems.append(f"patch must match exactly once, matched {count} times: {find[:80]}")
            continue
        text = text.replace(find, replace)
        patched += 1
    text, removed = remove_notes(text, config["labels"])
    text = tidy(text)

    prose = "\n".join(chunk for code, chunk in split_fences(text) if not code)
    pattern = label_pattern(config["labels"])
    left = [prose[a:b] for a, b in bracket_groups(prose) if pattern.search(prose[a:b]) and prose[b:b + 1] != "("]
    problems += [f"a labelled note is left: {g[:80]}" for g in left]
    if prose.count("[") != prose.count("]"):
        problems.append(f"unbalanced brackets: {prose.count('[')} opening, {prose.count(']')} closing")
    problems += [f"required text is missing: {s}" for s in config["must_contain"] if s not in text]
    problems += [f"forbidden text is present: {s}" for s in config["forbid"] if s in text]

    report = [f"lines {len(source.rstrip().split(chr(10)))} -> {len(text.rstrip().split(chr(10)))}, "
              f"characters {len(source)} -> {len(text)}",
              f"sections cut: {len(cut)}" + "".join(f"\n  - {h} ({n} lines)" for h, n in cut),
              f"notes removed: {len(removed)}, patches applied: {patched}"]
    long_notes = [g for g in removed if len(g) > config["long_note_chars"]]
    if long_notes:
        report.append(f"READ THESE: {len(long_notes)} long note(s) removed; check that none holds a rule")
        report += [f"  - {' '.join(g.split())}" for g in long_notes]
    return text, report, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("master", nargs="?", help="the labelled prompt you edit")
    ap.add_argument("output", nargs="?", help="the production copy to write")
    ap.add_argument("--config", help="JSON with labels, sections, patches and checks")
    ap.add_argument("--check", action="store_true", help="write nothing; fail if the output file is out of date")
    ap.add_argument("--force", action="store_true", help="write even though a check failed")
    ap.add_argument("--print-config", action="store_true", help="print the default config and stop")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if a.print_config:
            print(json.dumps(DEFAULTS, indent=2))
            return 0
        if not a.master or not a.output:
            ap.error("give the master file and the output file")
        if Path(a.master).resolve() == Path(a.output).resolve():
            raise InputError("the output would overwrite the master")
        if a.check and a.force:
            raise InputError("--check and --force do not go together")
        text, report, problems = build(read(a.master), load_config(a.config))
        print("\n".join(report))
        for p in problems:
            print(f"PROBLEM: {p}")
        if a.check:
            current = read(a.output) if Path(a.output).is_file() else None
            if problems:
                print("CHECK FAILED: the master does not build cleanly")
                return 1
            if current != text:
                print(f"CHECK FAILED: {a.output} is {'missing' if current is None else 'out of date'}")
                return 1
            print(f"CHECK OK: {a.output} matches the master")
            return 0
        if problems and not a.force:
            print("NOT WRITTEN: fix the problems above (or pass --force)")
            return 1
        Path(a.output).write_text(text, encoding="utf-8", newline="\n")
        print(f"WRITTEN: {a.output}" + (" (forced, with problems)" if problems else ""))
        return 1 if problems else 0
    except (InputError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except (TypeError, ValueError, KeyError, AttributeError) as e:
        print(f"error: bad value in the config ({type(e).__name__}: {e})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
