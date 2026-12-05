# Project direction and first-release goals

[简体中文](PROJECT.md) | [English](PROJECT.en.md)

The kit is source-available for noncommercial use; see the [licensing guide](LICENSING.en.md).

小屋有画 DBDXW turns visual-style research into a production toolkit with replaceable content, repeatable execution, checkable results and maintainable rules. It serves creators, educators, design researchers and the AI assistants helping them.

We ask four questions: can a rule explain a design choice; does it survive a topic change; can someone without the development context use the package and instructions; and how do failures improve the rules without losing evidence?

## How the project developed

Initiated by **Zhang Huaisen (Dabing’s Xiaowu / 张怀森（大冰的小屋）)**, the project began with our analysis of *The Last Boring Slide*. [Dabing](https://github.com/dabingfy-dot) then provided the Style Pack Upgrade Kit and essential methodological support. We extracted a runnable template from City Water, tested transfer with the Learning Feedback Loop, and asked a fresh-context assistant to create a Shopping Cart Bug Fix example.

These three examples cover two relationship types: a bottleneck and a single-card loop. The first release includes the parts with evidence, the failures encountered, and the limits of what can be generalized.

## First public release: v0.2.1

| Goal | Deliverable | How to check |
|---|---|---|
| Replace content | Five configurations, three finished topics | Preflight and preview; the replacement configuration changes copy, objects, fonts and timing |
| Rerun production | Engine, pinned dependencies, fonts, assets and instructions | Fresh environment, actual render and verification |
| Evaluate the process | Media reports, hashes, frame checks and manual review guidance | Separate automated checks, author review, user acceptance and independent use |
| Maintain learning | Rule registry, failure records and contribution guide | Rule changes require cases and regression evidence |
| Prepare public distribution | Homepage, showcases, notices and sanitized summaries | Explicit file allowlist, publication checks and archive integrity |

The public package is curated from the internal v0.2.1 bundle. Raw private logs remain local; necessary configuration, unchanged media, reproducible checks and clearly identified summaries are included. Package and engine versions are tracked separately.

## Next steps — not yet completed

1. Record fresh installation and rendering on Linux, Windows and another macOS machine. A CI pass applies only to its actual environment.
2. Ask human beginners to create a new topic using only the public instructions, recording friction, time and needed assistance.
3. Choose the next relationship type from a real need, demonstrate it in a new topic and check old topics before generalizing it into the engine.
4. Improve overlap diagnostics, configuration migration and maintenance automation, retaining manual viewing and listening.

We do not promise dates, arbitrary-input automatic production or universally successful visual results. Progress is judged by reproducible cases and resolved failures.
