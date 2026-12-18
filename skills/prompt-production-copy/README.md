# prompt-production-copy

**Keep your reasons, dates and to-dos inside your master prompt, and give the model a clean copy built by code.**

*Python CLI and Claude Code skill*

![License: MIT](https://img.shields.io/badge/License-MIT-green) ![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-8A2BE2) ![Language: Python](https://img.shields.io/badge/language-Python-blue)

## See it in ten seconds

```
python scripts/production_copy.py examples/master.md examples/production.md --config examples/config.json
```

```
lines 18 -> 11, characters 804 -> 397
sections cut: 2
  - ## Change history (4 lines)
  - ## Open items (3 lines)
notes removed: 3, patches applied: 1
READ THESE: 2 long note(s) removed; check that none holds a rule
  - [MEASURED: our ten best rated replies were all shorter than this]
  - [TODO: ask the workshop whether same-day can be promised for flat tyres]
WRITTEN: examples/production.md
```

A line of the master:

```
RULE 3: Name the price only if it is in the price list. [DECISION 2026-03-02: a guessed price cost us a refund once, so when the list has no price, say that the workshop will confirm it]
```

The same line in the copy:

```
RULE 3: Name the price only if it is in the price list. When the list has no price, say that the workshop will confirm it.
```

The shop in the example is invented.

## Why this exists

A master prompt that has been worked on for a while is full of notes: why a rule exists, when it was decided, what is still unproven. You need them. The model does not, and some of them confuse it. Deleting them by hand means keeping two files, and the two drift apart.

The trap is that some notes are not only notes. "A guessed price cost us a refund once, so say the workshop will confirm it" is history and also an instruction. A blind clean-up loses the instruction. This tool lists long removed notes so that you read them, and lets you turn one into a plain sentence with a patch.

## How it works

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Georgia, serif","primaryColor":"#1F3026","primaryTextColor":"#C7B3A3","primaryBorderColor":"#8F8E66","lineColor":"#8F8E66","edgeLabelBackground":"#1F3026","tertiaryTextColor":"#C7B3A3"}}}%%
flowchart TD
    M["Master prompt, the only file you edit"]:::cBase --> T["production_copy.py"]:::cTool
    C["config.json: labels, sections, patches, checks"]:::cBase --> T
    T --> Q{"Checks pass?"}:::cBase
    Q -->|"no"| P["Problems listed, nothing written"]:::cOut
    Q -->|"yes"| O["Production copy and a report"]:::cOut
    O --> H{"Did a removed note hold a rule?"}:::cGate
    H -->|"yes: add a patch"| C
    H -->|"no"| U["Use the copy"]:::cOut
    classDef cBase fill:#1F3026,stroke:#8F8E66,color:#C7B3A3,stroke-width:1.5px
    classDef cGate fill:#582377,stroke:#A3787B,color:#E6D9CC,stroke-width:1.5px
    classDef cTool fill:#C7B3A3,stroke:#8F8E66,color:#1D0C15,stroke-width:1.5px
    classDef cOut fill:#77732C,stroke:#C7B3A3,color:#F2E8DD,stroke-width:1.5px
```

The build, in order: cut the named sections, delete the named sentences, apply your patches, remove the labelled bracket notes, tidy blank space, then check.

It refuses to write when:

- a section, sentence or patch target in the config is not there (the master changed under the config);
- a patch matches more than once;
- a labelled note is still in the text, or brackets do not balance;
- a `must_contain` line is gone, or a `forbid` string is present.

Note removal leaves alone: fenced code blocks (backtick fences), Markdown links, placeholders without a label such as `[STAFF NAME]`, and words that only contain a label (`[OPENING LINE]` is not the label `OPEN`).

## Quick start

```
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
cd check-ai-writing-kit/skills/prompt-production-copy
python scripts/selftest.py
python scripts/production_copy.py examples/master.md examples/production.md --config examples/config.json
python scripts/production_copy.py examples/master.md examples/production.md --config examples/config.json --check
```

The last command ends with `CHECK OK: examples/production.md matches the master`.

## Options

| Option | Meaning |
|---|---|
| `--config FILE` | JSON that sets the keys below |
| `--check` | Write nothing; exit 1 if the copy is missing or out of date |
| `--force` | Write even though a check failed |
| `--print-config` | Print the default config |

| Config key | Meaning |
|---|---|
| `labels` | Words that mark a bracket note. Whole words, case sensitive. Default: NOTE, TODO, SOURCE, DECISION, MEASURED, UNVERIFIED, DRAFT, OPEN QUESTION |
| `cut_headings` | Markdown sections to remove, with their subsections |
| `cut_between` | For plain text: `{"from": "...", "to": "..."}` by the start of a line; `"to": null` cuts to the end |
| `cut_text` | Exact sentences to delete |
| `patches` | `{"find": "...", "replace": "..."}`, each must match exactly once |
| `must_contain` | Text the copy may never lose |
| `forbid` | Text that may not appear in the copy |
| `long_note_chars` | Removed notes longer than this are listed, default 150 |

Exit codes: 0 written or up to date, 1 a check failed, 2 input error.

## Use it as a Claude Code skill

```
# skip the clone if you already have it
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
mkdir -p ~/.claude/skills
cp -r check-ai-writing-kit/skills/prompt-production-copy ~/.claude/skills/
```

Then ask Claude Code to build the production copy of your prompt. `SKILL.md` makes it agree the config with you and show every patch before applying it.

## What makes it different

- It assumes notes can hide rules, and makes you look.
- A failed build leaves the old copy untouched.
- `--check` tells you when the copy is stale, so it can sit in a script before you publish a prompt.
- Plain Python, no template language: your master stays a normal document.

## How it compares

| Alternative | Where it is stronger | What this adds |
|---|---|---|
| Template engines with comment syntax, such as Jinja | Variables, loops, includes | Your existing bracket notes work without a new syntax |
| HTML comments in Markdown | A renderer hides them without any tool | A model given the raw file still reads comments; this removes the notes from the file |
| A search-and-replace in your editor | Nothing to install | Nested brackets, repeatable patches, checks and `--check` |
| Asking a model to clean the prompt | Can rewrite awkward sentences | The same output every run, with no silent rewording |

To keep the measurable rules of a prompt in step with a checking script, see the [prompt-rules-as-code](../prompt-rules-as-code/) skill next to this one.

## Requirements

| Tool | Needed for | How to get it |
|---|---|---|
| Python 3 | Everything | python.org |
| Claude Code | Only the skill use | Anthropic |

## Test it yourself

```
python scripts/selftest.py
```

It builds a small labelled master at run time, breaks each check on purpose, and ends with `SELFTEST OK 28/28`.

## FAQ

**Will it remove my placeholders?**
Only if a placeholder contains one of your labels as a whole word.

**My notes are not in square brackets.**
Then it will not see them. Put them in a section and cut the section.

**A sentence says "see section 9" and section 9 is cut. Is that caught?**
Only if you add `"see section 9"` to `forbid`.

## Limitations

- It understands square-bracket notes, Markdown headings and line-start ranges. Nothing else.
- Note removal and space tidying skip backtick code fences, so a note inside one stays. `cut_text`, `cut_between` and `patches` work on the whole file, fences included. `~~~` fences are not recognised.
- It collapses double spaces and extra blank lines outside code fences.
- A short note that holds an instruction is removed without being listed. Lower `long_note_chars` or read the removed text against the master.
- It does not test whether a model behaves better with the clean copy.
- It is not a secret scanner.
- Tested on Python 3.12 on Windows 11 with the selftest and the example.

## License

MIT. See [LICENSE](LICENSE).
