# 第一次运行

[简体中文](START-HERE.md) | [English](START-HERE.en.md)

目标：从解压的包生成一个新的 MP4。首次安装 Python 依赖需要联网；渲染不需要模型账号或联网。

## 1. 打开正确的文件夹

解压后，在终端进入同时含有 `render.py`、`requirements.txt` 和 `scripts` 的 `spatial-story-kit-DBDXW` 文件夹。后面的命令都在这里执行。

## 2. 找到解释器并安装依赖

macOS/Linux 执行：

```sh
python3 scripts/setup_env.py
```

Windows PowerShell 执行：

```powershell
py scripts/setup_env.py
```

这条命令用标准库寻找本机 **Python 3.11 或 3.12**，建立新的 `.venv`，安装 requirements.txt 的固定版本。启动命令本身可由较旧的 Python 3.9 运行；它会选合适的解释器建环境。不会安装 Python 或 FFmpeg，不会覆盖已有 `.venv`。

**做完应看到**：“找到 Python …”和“环境检查通过”。如果最后提示缺少 FFmpeg，Python 依赖已经装好，接着做第 3 步。其他错误按下表处理后再继续。

| 看到什么 | 接下来做什么 |
|---|---|
| `python3` 或 `py` 也找不到 | 先按下方“没有合适的 Python”安装，再回到本步 |
| 没有找到 Python 3.11/3.12 | 使用下方安装指引；不要把系统的 3.9 当作已验证运行环境 |
| 已装解释器但不在 PATH | 执行 `python3 scripts/setup_env.py --python "/完整路径/python3.11"`；Windows 用 `py` 启动脚本并填对应 python.exe 的路径 |
| 环境目录已存在，未修改 | 运行 `.venv/bin/python scripts/doctor.py`；Windows 为 `.\.venv\Scripts\python.exe scripts/doctor.py`。通过后直接到第 4 步 |
| pip 网络/下载失败 | 保留错误输出；用已有环境的 `.venv/bin/python -m pip install -r requirements.txt` 重试，然后运行 doctor。无需删除整个工程 |

只想检查会选哪个解释器，可运行 `python3 scripts/setup_env.py --probe`，不会安装或写入。需要建立另一份环境时用 `--env 新目录`；后续命令里的 `.venv` 也要换成新目录。

### 没有合适的 Python

可从 [Python 官方下载页](https://www.python.org/downloads/)选择 Python 3.11/3.12，安装后重新打开终端。本包没有验证 3.13 及更高版本。

已有 uv 的使用者可以建立指定版本的环境：

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python scripts/doctor.py
```

Windows 将后两条的解释器路径换成 `.venv\Scripts\python.exe`。uv 会查找或按需下载解释器；这是可选安装途径，本轮没有实测 uv/Windows/Linux 安装。依据：[uv 安装 Python](https://docs.astral.sh/uv/guides/install-python/)、[环境管理](https://docs.astral.sh/uv/pip/environments/)。本轮实测是 macOS 上已有 Python 3.11、全新 venv、固定依赖安装与完整渲染。

## 3. 检查 FFmpeg

运行 `ffmpeg -version` 和 `ffprobe -version`，两条都应显示版本。如果找不到，安装包含这两个命令的 FFmpeg：macOS 已有 Homebrew 时运行 `brew install ffmpeg`；其他系统使用 [FFmpeg 官方下载入口](https://ffmpeg.org/download.html)。安装并加入 PATH 后重新打开终端。

再次运行 `.venv/bin/python scripts/doctor.py`。**看到“环境检查通过”才继续**。doctor 只读取版本，不修改系统；机器可读报告使用 `--json`。

## 4. 先输出预览，再渲染

macOS/Linux 逐条执行；Windows 把开头 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe`。

```sh
.venv/bin/python render.py check --config examples/cart-shipping.json
.venv/bin/python render.py preview --config examples/cart-shipping.json --out output/my-cart-preview
```

第一条应显示 `frames_checked` 等结果。第二条后，打开 `output/my-cart-preview/preview-contact.jpg`。检查开头、转场、修正和结尾；特别看文字有没有压线。`check` 通过只说明边界等技术项通过。

```sh
.venv/bin/python render.py render --config examples/cart-shipping.json --out output/my-cart
.venv/bin/python render.py verify --out output/my-cart
```

成功后打开 `output/my-cart/video.mp4` 播放；verify 应显示 `passed: true`。样片为 40 秒无声演示。渲染输出目录须为空，再跑请换成 `output/my-cart-2`。不要覆盖随包的历史证据目录。

## 5. 换成自己的题目

将 `examples/cart-shipping.json` 复制为同目录下的 `my-topic.json`。按 [配置字段表](CONFIGURATION.md)和[闭环说明](LEARNING-LOOP.md)修改，把上述命令的配置路径换成自己的文件。素材路径相对于 JSON 所在文件夹，不能随意挪走配置而不调整路径。

**遇到文字压线**：先读 [实际失败与修正示例](validation/independent-onboarding/LAYOUT.md)。换题需要改内容和关系，改对象名字不会自动改变图形；本包仍只支持瓶颈和单卡片闭环。
