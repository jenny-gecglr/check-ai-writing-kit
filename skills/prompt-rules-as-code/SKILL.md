---
name: prompt-rules-as-code
description: Keep a master prompt and its Python check tool in one-to-one step with a rule matrix and a selftest. Use when a prompt rule is added or changed, when a new prompt needs a checker, or when someone asks whether the tool still matches the prompt.
---

# prompt-rules-as-code

The principle: every rule in the prompt that can be measured is checked by the Python tool. When the prompt changes, its tool has to change too. A tool that lags behind the prompt gives a false pass.

## Setup check (first run)

| Tool | Check command | If missing |
|---|---|---|
| Python 3 | `python --version` | Install Python 3 |
| The tool passes its own tests | `python -I -X utf8 ~/.claude/skills/prompt-rules-as-code/scripts/selftest.py` ends with `SELFTEST OK` | Do not use the tool until it does |
| A rules file exists with tagged rules | `python -I -X utf8 ~/.claude/skills/prompt-rules-as-code/scripts/rule_check.py matrix <rules file>` | Tag each rule `[R01] (check)` or `[R01] (review)`; see `examples/rules.md` |
| The checks belong to these rules | The same matrix run ends with `MATRIX OK` | Replace the example checks in `~/.claude/skills/prompt-rules-as-code/scripts/rule_check.py` with your own, together with the example rules, drafts and selftest cases. Keep one copy of the skill folder per prompt |

## When to use

While a prompt, workflow or rule is being changed; when a prompt is written for a new kind of work; when the user asks whether a rule is in the tool; before the latest version is shared.

## Steps

1. **State the new or changed rule first.** Record it as the user's decision, with the date: `[USER YYYY-MM-DD]`. Keep the date out of the rule line itself (put it on the line below), because the matrix reads every number in the rule line. **Gate:** show the planned change to the tool and the prompt, and wait for a yes.
2. **Build the rule matrix.** Each rule code in the prompt against each check in the tool. A measurable rule with no check is `MISSING`. A rule that cannot be measured is marked `(review)`: a reader checks it.
3. **Back up the old tool** as `rule_check_before_<reason>_<date>.py` (never overwrite a backup), then add or change the check. Do the tool first, then the prompt.
4. **Run the selftest.** Add a case that breaks the new rule on purpose. The tool is not used until the selftest is OK. One run, one report, in the foreground.
5. **Optional coverage gate**, if you keep a list of candidate rules: `rule_check.py candidates <rules> <candidates>` must exit 0 before the prompt counts as complete.
6. **A pass is not a quality verdict.** The tool measures form only. For quality, read the draft against a good example.
7. **Change the prompt, the workflow and the tool together.** One does not move while the others stay. Note the revision (`rN`) and date next to the prompt.
8. **Share only the latest version,** and only after asking: show the exact destination and who can see it. Keep old versions locally.

## Commands

```
python -I -X utf8 ~/.claude/skills/prompt-rules-as-code/scripts/rule_check.py matrix ~/.claude/skills/prompt-rules-as-code/examples/rules.md
python -I -X utf8 ~/.claude/skills/prompt-rules-as-code/scripts/rule_check.py check ~/.claude/skills/prompt-rules-as-code/examples/rules.md ~/.claude/skills/prompt-rules-as-code/examples/draft_ok.txt
python -I -X utf8 ~/.claude/skills/prompt-rules-as-code/scripts/rule_check.py candidates ~/.claude/skills/prompt-rules-as-code/examples/rules.md ~/.claude/skills/prompt-rules-as-code/examples/candidates.md
```

Exit codes: 0 clean, 1 findings, 2 input error (`check` also returns 2 when the matrix is not clean).

## Output

The rule matrix (missing, extra and mismatched rules), the selftest result (passed/total) and the list of changed files. Show the change list to the user at the end and ask for approval before the prompt, notes or shared copies are changed.

## Do not

- Change the prompt without showing the user and getting approval.
- Use the tool while its selftest fails.
- Share an old or undated version.
- Hand a rule that Python can measure to a human or model reviewer.
