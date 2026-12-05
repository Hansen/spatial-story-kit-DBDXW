# Run your first example

[简体中文](START-HERE.md) | [English](START-HERE.en.md)

Goal: generate a new MP4 from the extracted package. Installing Python dependencies initially needs internet access. Rendering does not require a model account or network connection. Some command-line messages remain in Chinese; expected signals are explained below.

## 1. Open the project directory

In a terminal, enter the extracted folder containing `render.py`, `requirements.txt` and `scripts/`. Run every command below there.

## 2. Create the Python environment

On macOS/Linux:

```sh
python3 scripts/setup_env.py
```

On Windows PowerShell:

```powershell
py scripts/setup_env.py
```

The launcher can run with Python 3.9, but looks for **Python 3.11 or 3.12** to create a new `.venv` and install `requirements.txt`. It does not install Python or FFmpeg, and refuses to overwrite an existing environment.

Expected result: `找到 Python …` (Python found), followed by `环境检查通过` (environment check passed). If only FFmpeg is missing, the Python environment has been installed; proceed to step 3.

| Result | Next action |
|---|---|
| `python3` or `py` is unavailable | Install Python 3.11/3.12 from the [official site](https://www.python.org/downloads/), reopen the terminal, then retry |
| No supported interpreter found | Install 3.11/3.12; Python 3.13+ is not validated by this release |
| Interpreter installed but absent from PATH | Use `python3 scripts/setup_env.py --python "PATH_TO_PYTHON_EXECUTABLE"`; on Windows launch with `py` and provide the full python.exe path |
| Environment already exists | Run `.venv/bin/python scripts/doctor.py`; if it passes, go to step 4 |
| Dependency download failed | Retry `.venv/bin/python -m pip install -r requirements.txt`, then run doctor |

Windows equivalents use `.\.venv\Scripts\python.exe` in place of `.venv/bin/python`.

`python3 scripts/setup_env.py --probe` checks interpreter discovery without writing files. To create another environment, use `--env NEW_DIRECTORY` and adjust later commands accordingly.

## 3. Check FFmpeg

Run these separately:

```sh
ffmpeg -version
ffprobe -version
```

Both should print their versions. If missing, install FFmpeg with both executables from the [official download options](https://ffmpeg.org/download.html), add them to PATH and reopen the terminal. On macOS with Homebrew already installed, `brew install ffmpeg` is an option.

Run:

```sh
.venv/bin/python scripts/doctor.py
```

Continue only after `环境检查通过` (environment check passed). Doctor reads versions without changing your system. Use `--json` for a structured report. The documented Windows/Linux path has not yet been tested end to end here.

## 4. Check and preview

```sh
.venv/bin/python render.py check --config examples/cart-shipping.json
.venv/bin/python render.py preview --config examples/cart-shipping.json --out output/my-cart-preview
```

The first command should report `frames_checked`. Open `output/my-cart-preview/preview-contact.jpg` after the second. Inspect the opening, transitions, correction and ending. A passing technical check does not prove that text avoids every line or object.

## 5. Render and verify

```sh
.venv/bin/python render.py render --config examples/cart-shipping.json --out output/my-cart
.venv/bin/python render.py verify --out output/my-cart
```

Play `output/my-cart/video.mp4`. Verification should report `passed: true`. The example is 40 seconds and silent. Render output directories must be empty; use `output/my-cart-2` for another run.

## 6. Change the topic

Copy `examples/cart-shipping.json` to `examples/my-topic.json`. Keep it next to the originals so its relative asset paths still resolve. Edit the fields described in the [English homepage](README.en.md), then substitute the new configuration path in the commands above.

Object names do not change shapes automatically. The engine currently supports only bottlenecks and single-card loops. Detailed field references are available in Chinese: [configuration](CONFIGURATION.md), [loop behavior](LEARNING-LOOP.md), and [a real text-overlap fix](validation/independent-onboarding/LAYOUT.md).
