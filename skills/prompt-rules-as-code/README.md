# prompt-rules-as-code

**When a limit or a quoted word changes in your prompt but not in your checker, you hear about it before a draft passes.**

*Python CLI and Claude Code skill*

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-blueviolet)
![Python: standard library only](https://img.shields.io/badge/python-standard%20library%20only-informational)

## See it in ten seconds

The example prompt says a subject line may have 60 characters. Copy `examples/rules.md` to `stale.md`, change that to 50 there only, and the tool refuses to judge anything:

```text
$ python -I -X utf8 scripts/rule_check.py check stale.md examples/draft_ok.txt
- R01 MISMATCH: numbers in rule ['50'], in check ['60']
NOT CHECKED: fix the rule matrix first
```

With prompt and checks in step, a bad draft gets one line per rule:

```text
$ python -I -X utf8 scripts/rule_check.py check examples/rules.md examples/draft_bad.txt
R01 FAIL subject is 87 characters
R02 pass
R03 FAIL 1 sentence(s) too long, longest 33 words
R04 FAIL a paragraph has 6 sentences
R05 FAIL 1 exclamation mark(s)
R06 FAIL banned: revolutionary
RESULT FAIL: 1/6 measurable rules passed
Still to be read by a person: R07, R08
```

## Why this exists

A long prompt collects rules. Some of them can be measured: a length limit, a banned word, a maximum sentence length. A script can check those, but only as long as the script is updated with the prompt. When a limit changes in one file and not in the other, the script keeps passing drafts that break the current rule.

## How it works

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Georgia, serif","primaryColor":"#1F3026","primaryTextColor":"#C7B3A3","primaryBorderColor":"#8F8E66","lineColor":"#8F8E66","edgeLabelBackground":"#1F3026","tertiaryTextColor":"#C7B3A3"}}}%%
flowchart LR
    P["Prompt with tagged rules"]:::cBase --> M["rule_check.py matrix"]:::cTool
    C["One check per rule"]:::cBase --> M
    M -->|"missing, extra or mismatch"| F["Fix tool or prompt"]:::cBase --> M
    M -->|"MATRIX OK"| K["rule_check.py check"]:::cTool
    D["Draft"]:::cBase --> K
    K --> R["Pass or fail per rule,<br/>plus rules for a reader"]:::cOut
    classDef cBase fill:#1F3026,stroke:#8F8E66,color:#C7B3A3,stroke-width:1.5px
    classDef cTool fill:#C7B3A3,stroke:#8F8E66,color:#1D0C15,stroke-width:1.5px
    classDef cOut fill:#77732C,stroke:#C7B3A3,color:#F2E8DD,stroke-width:1.5px
```

What happens when a rule changes:

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Georgia, serif","primaryColor":"#1F3026","primaryTextColor":"#C7B3A3","primaryBorderColor":"#8F8E66","lineColor":"#8F8E66","edgeLabelBackground":"#1F3026","tertiaryTextColor":"#C7B3A3"}}}%%
flowchart LR
    A{"You decide<br/>a rule change"}:::cGate --> B["Back up the tool"]:::cBase
    B --> C["Change check and prompt"]:::cBase
    C --> S["selftest.py"]:::cTool --> M["matrix"]:::cTool
    M --> O{"You approve<br/>the change list"}:::cGate
    classDef cBase fill:#1F3026,stroke:#8F8E66,color:#C7B3A3,stroke-width:1.5px
    classDef cGate fill:#582377,stroke:#A3787B,color:#E6D9CC,stroke-width:1.5px
    classDef cTool fill:#C7B3A3,stroke:#8F8E66,color:#1D0C15,stroke-width:1.5px
```

1. Tag each rule in your prompt: `- [R01] (check) ...` or `- [R07] (review) ...`.
2. Write one function per `(check)` rule in `scripts/rule_check.py`, registered with `@check("R01", numbers=(60,))`.
3. Run `matrix` until it says `MATRIX OK`.
4. Add a breaking case to `scripts/selftest.py` and run it.
5. Run `check` on a draft.

## Quick start

```bash
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
cd check-ai-writing-kit/skills/prompt-rules-as-code
python -I -X utf8 scripts/selftest.py
python -I -X utf8 scripts/rule_check.py matrix examples/rules.md
python -I -X utf8 scripts/rule_check.py check examples/rules.md examples/draft_ok.txt
python -I -X utf8 scripts/rule_check.py check examples/rules.md examples/draft_bad.txt
```

## Options

| Command | What it does | Exit codes |
|---|---|---|
| `matrix RULES` | Lists missing, extra and mismatched rules | 0 clean, 1 findings, 2 input error |
| `check RULES DRAFT` | Runs the measurable rules on a draft | 0 pass, 1 fail, 2 input error or dirty matrix |
| `candidates RULES CANDIDATES` | Optional: every proposed rule was answered yes or no and the file agrees | 0 covered, 1 gaps, 2 input error |
| `--help` | Usage | 0 |

## Use it as a Claude Code skill

```bash
# skip the clone if you already have it
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
mkdir -p ~/.claude/skills
cp -r check-ai-writing-kit/skills/prompt-rules-as-code ~/.claude/skills/
```

Then ask, for example, "does the checker still match my prompt?". [SKILL.md](SKILL.md) has the assistant back up the tool, change it together with the prompt, and ask before the prompt is touched.

## What makes it different

- The rules file is the prompt itself. There is no second rule list to maintain.
- The matrix compares values, not only rule ids: the numbers and "quoted words" in a rule line must equal the ones the check declares.
- Rules that cannot be measured are labelled, not dropped.
- `check` refuses to judge a draft while the matrix is not clean.
- Standard library only.

## How it compares

| | This skill | Reading prompt and script side by side | A prompt evaluation framework (promptfoo and similar) | A prose linter (Vale and similar) |
|---|---|---|---|---|
| Finds a rule with no check | Yes | If you are careful | Not its purpose | Not its purpose |
| Finds a limit changed in one place only | Yes, for numbers and quoted words | If you are careful | Not its purpose | Not its purpose |
| Tests model outputs across many cases | No | No | Yes, much stronger | No |
| Ready-made style rules | No, you write them | No | Some assertions | Yes, much stronger |

## Requirements

| Tool | Needed for | How to get it |
|---|---|---|
| Python 3 (developed with 3.12) | Everything | [python.org](https://www.python.org/downloads/) |
| Claude Code, or another agent that reads `SKILL.md` | Only to use it as a skill | Optional |

No third-party packages and no network access.

## Test it yourself

```bash
python -I -X utf8 scripts/selftest.py
```

Every check gets a draft that breaks it on purpose. A clean run ends with `SELFTEST OK 35/35`.

## FAQ

**Does a passing result mean the draft is good?**
No. It means the measurable rules hold. Read the draft as well.

**Can I use the example checks as they are?**
They match `examples/rules.md`, a made-up product update email. Replace them with checks for your own rules, and replace the example rules, drafts and `selftest.py` cases with them: the shipped selftest covers only the example. Keep one copy of the skill folder per prompt.

**What is the coverage gate?**
An optional table of candidate rules with a yes or no for each. Accepted candidates must be in the rules file, rejected ones must not, and no rule may be in the file without having been asked about.

**Why does a date in a rule line cause a mismatch?**
The matrix reads every number in a rule line. Keep dates and examples on a separate line.

## Limitations

- The matrix compares numbers and double-quoted words. It cannot tell whether a check function actually implements the sentence, so "at most" turned into "at least" goes unnoticed. The selftest has to cover that.
- A rule must fit on one line.
- Sentence and word splitting is simple and aimed at English; abbreviations such as "e.g." split sentences.
- The example draft format is "first line is the subject, the rest is the body". Change `split_draft` for other formats.
- The coverage gate checks that a rule id is present, not what the rule says.

## License

MIT. See [LICENSE](LICENSE).
