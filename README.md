# check-ai-writing-kit

<img src="assets/banner.jpg" alt="check-ai-writing-kit" width="770">

**A kit of 4 Claude Code skills that together check what a language model wrote with code, so a rule you set is not a rule you only hope was followed.**

*Collection of Claude Code skills, each with a Python CLI*

A model told to keep every word, to follow your rule list or to stay away from your old scripts can still drift, and the result reads well enough that nobody notices. Each skill here checks one of those promises with a Python script and prints what failed, so the answer does not depend on asking a model.

| Skill | What it does | Needs |
|---|---|---|
| [prompt-rules-as-code](skills/prompt-rules-as-code/) | Keeps a master prompt and its Python checker in step with a rule matrix | Python 3 |
| [video-script-checker](skills/video-script-checker/) | Measures rhythm, repetition, copying and call-to-action placement in a video script | Python 3 |
| [safe-ai-punctuation](skills/safe-ai-punctuation/) | Proves that a model which punctuated a transcript changed no word | Python 3, a model of your choice |
| [prompt-production-copy](skills/prompt-production-copy/) | Builds a clean copy of a master prompt without your bracketed working notes | Python 3 |

**Needs:** Python 3, standard library only. The checks call no model; the punctuation step of `safe-ai-punctuation` uses a model of your choice.

Every skill folder has its own `README.md` (examples, options, limits) and `SKILL.md`.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg) ![Claude Code skills](https://img.shields.io/badge/Claude%20Code-4%20skills-582377.svg)

## Try one skill

safe-ai-punctuation on its example: a punctuated copy of a short talk in which four words were edited by hand.

```bash
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
cd check-ai-writing-kit/skills/safe-ai-punctuation
python scripts/punct_guard.py verify examples/talk_raw.txt examples/talk_punctuated_bad.txt
```

```
raw words: 161   punctuated words: 160   longest sentence: 19 words
REMOVED at word 3: ...hello everyone [um -> ] today i want to...
CHANGED at word 32: ...living in it it [does not -> doesn't] need much it needs...
CHANGED at word 96: ...back but it was [sulky -> sluggish] for a few days...
ADDED   at word 130: ...then flour and you [ -> simply] wait do not panic...
FAIL: 4 difference(s). Do not use this punctuated file.
```

## Where each one fits

Each skill works on its own. You do not need the others to use one.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Georgia, serif","primaryColor":"#1F3026","primaryTextColor":"#C7B3A3","primaryBorderColor":"#8F8E66","lineColor":"#8F8E66","edgeLabelBackground":"#1F3026","tertiaryTextColor":"#C7B3A3"}}}%%
flowchart LR
    M["Master prompt"] --> C["prompt-production-copy"]
    C --> D["Model writes a draft"]
    M --> R["prompt-rules-as-code"]
    D --> R
    D --> L["video-script-checker"]
    T["Raw transcript"] --> P["Model adds punctuation"]
    P --> G["safe-ai-punctuation"]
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

## Install as Claude Code skills

```bash
git clone https://github.com/jenny-gecglr/check-ai-writing-kit
mkdir -p ~/.claude/skills
cp -r check-ai-writing-kit/skills/prompt-rules-as-code ~/.claude/skills/
```

Change the skill name for another one, or copy all of them with `cp -r check-ai-writing-kit/skills/* ~/.claude/skills/`. The commands are written for bash; on Windows use Git Bash.

## Limits

- The checks are mechanical: they count, compare and match. None of them judges whether a text is good or true.
- The text tools are built for English only.

## License

MIT. See [LICENSE](LICENSE).
