# 小屋有画 DBDXW

[简体中文](README.md) | [English](README.en.md)

**Source-available, noncommercial use.** Code: PolyForm Noncommercial 1.0.0. Documentation and media: CC BY-NC 4.0. See the [licensing guide](LICENSING.en.md) for scope, attribution and third-party exceptions.

**Bring ideas to life. Share how they are made.**

小屋有画 DBDXW is a toolkit for animated explanations you can adapt to a new topic and run again. Moving shapes, changing numbers and visible steps help explain how things work. Start from an example and edit its copy, shapes, fonts and timing, with help from an AI assistant if needed. You still need to follow the setup instructions, run the tools and review the finished video.

Initiated by **Zhang Huaisen (Dabing’s Xiaowu / 张怀森（大冰的小屋）)**, this project began with our analysis of *The Last Boring Slide*. With the Style Pack Upgrade Kit and methodological support provided by **Dabing**, we developed a runnable workflow: edit copy, objects, fonts and timing in JSON, then use Python and FFmpeg to produce previews, MP4s and verification reports.

The kit is for creators, educators, design researchers and AI assistants who are comfortable editing configuration files. It brings together design rules, production templates, evidence and maintenance records. Package **v0.2.1**, render engine **v0.2.0**. This first-release candidate is being prepared for review in a private GitHub repository. It has not been publicly released. [Project direction](PROJECT.en.md) · [Acknowledgments](CREDITS.en.md)

## What the first release delivers

- **Change the topic:** three topics demonstrate two relationships—a bottleneck and a single-card feedback loop. Copy, independent shapes, fonts and timing are editable. Objects baked into a background image require a replacement image to change their appearance.
- **Run it again:** pinned Python dependencies, redistributable fonts, relative asset paths, environment diagnostics and rendering commands. Rendering needs no model account or network connection.
- **Evaluate the result:** frame-by-frame preflight checks, hashes, media specifications and full decoding, alongside a manual viewing checklist. Automated success is not aesthetic acceptance.
- **Maintain what you learn:** actual failures, fixes and a rule registry. A fresh-context assistant used only the v0.2 package and instructions to create the third topic; the friction it encountered informed v0.2.1.

Evidence covers one macOS host, two Python versions and one fresh-context assistant trial. It does not establish successful use by human beginners, on every operating system, or for arbitrary topics.

## Three runnable examples

Click a poster to open its MP4. If GitHub offers a download, save the video and play it locally. After downloading the repository, you can also open the [English local gallery](index.en.html) in a browser. **The sample videos themselves use Chinese text; the English documentation does not change their content.**

| City Water · 30s · ambient audio | Learning Feedback Loop · 34s · silent | Shopping Cart Bug Fix · 40s · silent |
|---|---|---|
| [![City Water](output/city-water/decoded-frames/frame-04.png)](output/city-water/video.mp4) | [![Learning Feedback Loop](output/learning-feedback/decoded-frames/frame-04.png)](output/learning-feedback/video.mp4) | [![Shopping Cart Bug Fix](output/cart-shipping/decoded-frames/frame-04.png)](output/cart-shipping/video.mp4) |
| Supply → bottleneck → endpoint; a flat relationship expands into a spatial scene | One exercise card: 54 → feedback and decomposition → 56 → retry | One order: missing shipping, 158 → corrected total, 170 → regression check |
| [Configuration](examples/city-water.json) · [Contact sheet](output/city-water/decoded-contact.jpg) | [Configuration](examples/learning-feedback.json) · [Failure record, Chinese](validation/learning-feedback/CASE.md) | [Configuration](examples/cart-shipping.json) · [Onboarding record, Chinese](validation/independent-onboarding/CASE.md) |

These are mechanism demonstrations. City Water is not a measured water-system model. The other examples are fictional calculations, not a learning-effect study or real transactions. `replacement-check.json` tests four kinds of substitution within the water topic; it is not a fourth topic.

## Quick start

Download and extract the repository ZIP. In a terminal, enter the folder containing `render.py`, `requirements.txt` and `scripts/`. You need **Python 3.11 or 3.12**, plus **ffmpeg and ffprobe** on PATH. The first dependency installation needs internet access. See the [step-by-step guide](START-HERE.en.md) for installation and troubleshooting.

On macOS/Linux:

```sh
python3 scripts/setup_env.py
.venv/bin/python scripts/doctor.py
.venv/bin/python render.py check --config examples/cart-shipping.json
.venv/bin/python render.py preview --config examples/cart-shipping.json --out output/my-preview
.venv/bin/python render.py render --config examples/cart-shipping.json --out output/my-cart
.venv/bin/python render.py verify --out output/my-cart
```

On Windows PowerShell, use `py scripts/setup_env.py`, then replace `.venv/bin/python` with `.\.venv\Scripts\python.exe` in the remaining commands. Windows/Linux instructions have not been validated end to end in this release.

The setup script finds a supported interpreter, creates a new `.venv` and installs pinned dependencies. It does not install Python or FFmpeg, or overwrite an existing environment. With an existing environment, start at `doctor.py`. Some CLI messages are currently in Chinese.

Inspect `output/my-preview/preview-contact.jpg`, then play `output/my-cart/video.mp4`. Verification should return `passed: true`. Rendering requires an empty output directory; use a new directory name for another run.

## Make your own topic

Copy `examples/cart-shipping.json` to a new file in the **same directory**. First state who receives what feedback, what changes, and how the change will be checked. Then edit:

| What to change | Configuration fields | What to check |
|---|---|---|
| Copy | `texts[].text`, `size`, `xy`, `color` | Split long copy into separate text items; inspect readability and overlap |
| Fonts | `fonts.title/body.file`, `index` | Paths are relative to the JSON file; check licensing, glyph coverage and layout |
| Objects | `scene.objects[].shapes`, `anchor`; optionally `scene.plate` | Names do not generate new shapes; paths and anchors need manual alignment |
| Timing | `timeline`, `texts[].at/fade`, object `motion`, token `states`, `qa.sample_times` | All use seconds; changing duration does not stretch the other fields automatically |

Positions and font sizes use a **1920×1080 design canvas**, even for smaller output sizes. The loop currently supports one moving card, with a closed path, full-duration motion keyframes and text windows that preserve its content during movement. Keep sample times on actual frame timestamps and no later than `duration - 1/fps`.

Run `check → preview → render → verify`, then watch the whole result. Safe-area checks do not detect every overlap between text and lines. See the [before/after layout example, Chinese](validation/independent-onboarding/LAYOUT.md). Detailed references are currently in Chinese: [configuration](CONFIGURATION.md) and [feedback loop](LEARNING-LOOP.md).

## Limits and participation

The engine supports 16:9 output, bottlenecks and single-card loops using 2D layers, shadows and local ripples. It does not implement true 3D, fluid simulation, arbitrary relationship generation, automatic collision avoidance, narration or a general video editor. [Limitations](LIMITATIONS.en.md)

The next priorities are cross-platform reproduction and real human-beginner trials, followed by new relationship types grounded in actual failures. [Contributing](CONTRIBUTING.en.md) · [Validation, Chinese](VALIDATION.md) · [Rules, Chinese](RULES.md)

## Special thanks

**We are deeply grateful to Dabing for the Style Pack Upgrade Kit and the essential methods it provided. Without that support, we could not have brought our initial style analysis to this stage.** Topic-transfer tests, acceptance loops, rule evidence and revalidation helped us turn observations into runnable, checkable and maintainable templates. We hope to share what we learned, including the failures and corrections. [Full acknowledgments](CREDITS.en.md)

Methodological support: **[Dabing / 大冰](https://github.com/dabingfy-dot)**<br>
His open-source project: **[Solo to Team · 一人成队](https://github.com/dabingfy-dot/solo-to-team-skills)**.

Project initiation and maintenance: **Zhang Huaisen (Dabing’s Xiaowu / 张怀森（大冰的小屋）)**. [About Xiaowu and its supplied venue list](XIAOWU.en.md). AI assistants helped implement, document and verify the project.

## Sources and license

The visual research began with Nikita / @fluxxrider’s *The Last Boring Slide*. This is an independent study and implementation. The original artwork’s code, screenshots, fonts and audio are not distributed here.

Project-owned code and configuration use **PolyForm Noncommercial 1.0.0**; original documentation and example media use **CC BY-NC 4.0**, only to the extent contributors hold licensable rights. [Noncommercial licensing guide](LICENSING.en.md) · [License scope](LICENSE). Source Han Sans fonts remain under their separate [OFL 1.1 license](assets/fonts/SourceHanSans-LICENSE.txt). The city background was generated for this project, the water audio was synthesized, and the other scenes use procedural graphics. AI-generated content is not claimed to be exclusive or necessarily copyrightable. [Detailed notices, Chinese](NOTICE.md) · [Asset register](ASSETS.json)
