# llm-output-guardrails

![llm-output-guardrails](assets/banner.jpg)

**Check what a language model wrote with code, so a rule you set is not a rule you only hope was followed.**

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg) ![Claude Code skills](https://img.shields.io/badge/Claude%20Code-4%20skills-582377.svg)

## The skills

| Skill | What it does | Needs |
|---|---|---|
| [prompt-rules-as-code](skills/prompt-rules-as-code/) | Keeps a master prompt and its Python checker in step with a rule matrix | Python 3 |
| [ai-script-craft-linter](skills/ai-script-craft-linter/) | Measures rhythm, repetition, copying and call-to-action placement in a video script | Python 3 |
| [llm-punctuation-guard](skills/llm-punctuation-guard/) | Proves that a model which punctuated a transcript changed no word | Python 3, a model of your choice |
| [prompt-production-copy](skills/prompt-production-copy/) | Builds a clean copy of a master prompt without your bracketed working notes | Python 3 |

Every skill folder has its own `README.md` (examples, options, limits) and `SKILL.md`.

## Where each one fits

Each skill works on its own. You do not need the others to use one.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Georgia, serif","primaryColor":"#1F3026","primaryTextColor":"#C7B3A3","primaryBorderColor":"#8F8E66","lineColor":"#8F8E66","edgeLabelBackground":"#1F3026","tertiaryTextColor":"#C7B3A3"}}}%%
flowchart LR
    M["Master prompt"] --> C["prompt-production-copy"]
    C --> D["Model writes a draft"]
    M --> R["prompt-rules-as-code"]
    D --> R
    D --> L["ai-script-craft-linter"]
    T["Raw transcript"] --> P["Model adds punctuation"]
    P --> G["llm-punctuation-guard"]
    R --> H{"You decide"}
    L --> H
    G --> H
    H --> O["Text you accept"]
    class M,D,T,P cBase
    class C,R,L,G cTool
    class H cGate
    class O cOut
    classDef cBase fill:#1F3026,stroke:#8F8E66,color:#C7B3A3,stroke-width:1.5px
    classDef cGate fill:#582377,stroke:#A3787B,color:#E6D9CC,stroke-width:1.5px
    classDef cTool fill:#C7B3A3,stroke:#8F8E66,color:#1D0C15,stroke-width:1.5px
    classDef cOut fill:#77732C,stroke:#C7B3A3,color:#F2E8DD,stroke-width:1.5px
```

## Related repositories

| Repository | How it relates |
|---|---|
| [youtube-automation-competitor-analysis](https://github.com/jenny-gecglr/youtube-automation-competitor-analysis) | A full workflow from a competitor study to a master prompt and a first script. The tools here can check text written that way. |

## Install

```bash
git clone https://github.com/jenny-gecglr/llm-output-guardrails
mkdir -p ~/.claude/skills
cp -r llm-output-guardrails/skills/prompt-rules-as-code ~/.claude/skills/
```

Change the skill name for another one, or copy all of them with `cp -r llm-output-guardrails/skills/* ~/.claude/skills/`. The commands are written for bash; on Windows use Git Bash.

To try a skill without installing it:

```bash
cd llm-output-guardrails/skills/prompt-rules-as-code
python scripts/selftest.py
```

## Limits

- The checks are mechanical: they count, compare and match. None of them judges whether a text is good or true.
- The text tools are built for English only.

## License

MIT. See [LICENSE](LICENSE).
