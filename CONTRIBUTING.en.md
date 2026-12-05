# Contributing

[简体中文](CONTRIBUTING.md) | [English](CONTRIBUTING.en.md)

We welcome new topics, reproduction reports, documented failures, clearer instructions and engine fixes. Explain the concrete issue, the changed behavior and what you actually checked. A copy edit does not need an artificial test.

## Local development

Follow [START-HERE.en.md](START-HERE.en.md), then run:

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/smoke.py
.venv/bin/python scripts/public_audit.py
```

Smoke tests are short engineering checks, not full-example visual acceptance. After engine changes, run check, preview, render and verify for affected topics, then watch the result. Preserve the bundled historical outputs; use new `output/my-*` directories.

## Contributing a topic

1. Write a one-sentence relationship: what feedback changes what action, or how a bottleneck affects an endpoint.
2. Add a configuration under examples. Use relative asset paths and record asset origin, author, license and SHA-256 in ASSETS.json. Do not contribute unauthorized artwork, system fonts, real orders or private conversations.
3. Provide previews for the opening, transition states, main change and ending. Watch the full final video and record the observer, problem timestamps and unchecked items.
4. Retain actual failures and fixes. Reusing a known relationship is not a new topology; completed still images are not acceptance of a finished video.
5. For a bundled example, deliberately update release.json, public-files.json, the homepage, asset register and release notes. Do not indiscriminately add generated outputs.

## Rules and compatibility

Edit rule-registry.json, then run `python scripts/sync_rules.py` to update RULES.md. Keep evidence and unproven scope. New relationship branches need meaningful contract checks and regression coverage for existing topics.

When fonts, dependencies, FFmpeg or the engine change, recheck affected results and record the actual environment. Track package and engine versions separately. Preserve old media as historical evidence; new renders get new directories and hashes.

## Language and venue information

Update both language versions of changed visitor documentation and preserve reciprocal language links. English venue labels are reading aids; keep supplied Chinese addresses intact. Changes to the venue list must update XIAOWU.md, XIAOWU.en.md and xiaowu-stores.json together, with a date and source from the venue.

## Licensing and submission

Contribute only content you have the right to license under the applicable terms: PolyForm Noncommercial 1.0.0 for code and configuration; CC BY-NC 4.0 for original documentation and media. Contributors retain their rights; submission means agreeing to include the contribution under its applicable license. Third-party assets retain their own licenses. See the [licensing guide](LICENSING.en.md). Record AI assistance and generated-media sources. Credit actual contributions accurately.

Before submitting, inspect the diff and public file allowlist. Remove personal paths, credentials, internal chats and environment dumps. Pattern scanning is not exhaustive. Do not post secrets in a public issue; see [SECURITY.md, Chinese](SECURITY.md).

A PR should explain the problem, changed behavior, commands and actual results, sample/failure locations, sources and remaining limits. If remote CI or an operating system was not tested, say so.
