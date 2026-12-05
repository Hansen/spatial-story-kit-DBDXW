# 小屋有画 DBDXW

[简体中文](README.md) | [English](README.en.md)

**源码公开、仅限非商用。** 代码：PolyForm Noncommercial 1.0.0；文档和媒体：CC BY-NC 4.0。具体范围、署名与第三方例外见 [使用许可](LICENSING.md)。

**把想法画出来，把方法留下来。**

一套可换题、可重跑的动态讲解工具包：用会移动的图形、变化的数字和清楚的步骤，把事情讲明白。你可以参考样片修改文字、图形、字体和节奏，也可以请 AI 助手协助；目前仍需按说明安装、运行并检查成片。

本项目由张怀森（大冰的小屋）发起，起于我们对《The Last Boring Slide》的画风拆解。在大冰老师提供的《画风包升级套件》及其方法支持下，我们把工作推进到可运行的工程：文案、对象、字体和时间轴写在 JSON 中，使用 Python 与 FFmpeg 输出预览、MP4 和验证报告。

项目面向愿意调整配置的创作者、教师、设计研究者与 AI 助手。它将**画风规则、制作模板、验收证据和维护记录**放在同一个工具包里。当前包版本 **v0.2.1**，渲染引擎 **v0.2.0**；这是首个公开版本；[下载 v0.2.1 发布包](https://github.com/Hansen/spatial-story-kit-DBDXW/releases/tag/v0.2.1)。仓库名称为 **spatial-story-kit-DBDXW**。[项目定位与路线](PROJECT.md) · [贡献与致谢](CREDITS.md)

## 首个公开版本要交付什么

1. **能换题**：三个题材展示瓶颈与单卡反馈闭环两种关系。文字、独立图形、字体、时序可编辑；烘焙在底图里的建筑需要换图才能改变外形。
2. **能重跑**：提供固定 Python 依赖、可分发字体、相对路径素材、环境诊断与四条制作命令；渲染不需要模型账号或网络。
3. **能验收**：逐帧预检、文件哈希、媒体规格与完整解码检查，加上人工观看清单。自动通过不等于审美验收。
4. **能维护**：保存真实失败、修正办法和规则登记表。独立助手仅拿 v0.2 包做第三题材，遇到的问题已回填到 v0.2.1。

首版验证范围是同一 macOS 宿主上的两版 Python，以及一次新上下文助手的独立上手。**尚未证明普通人类新手、跨系统安装或任意题材都能成功。**

## 三个可运行的题材

英文访客可选择 [English documentation](README.en.md) 和 [English gallery](index.en.html)；三条样片的画面文案仍为中文。

点击画面查看 MP4；GitHub 若显示下载页，下载后播放。也可下载仓库后用浏览器打开 [本地样片展厅](index.html)。

| 城市用水 · 30 秒、有环境声 | 学习反馈循环 · 34 秒、无声 | 购物车缺陷修复 · 40 秒、无声 |
|---|---|---|
| [![城市用水](output/city-water/decoded-frames/frame-04.png)](output/city-water/video.mp4) | [![学习反馈循环](output/learning-feedback/decoded-frames/frame-04.png)](output/learning-feedback/video.mp4) | [![购物车缺陷修复](output/cart-shipping/decoded-frames/frame-04.png)](output/cart-shipping/video.mp4) |
| 供给 → 瓶颈 → 末端；平面关系展开为空间场景 | 同一练习卡：54 → 提示与拆分 → 56 → 再试 | 同一订单：漏算运费 158 → 修正 170 → 回归检查 |
| [配置](examples/city-water.json) · [联系表](output/city-water/decoded-contact.jpg) | [配置](examples/learning-feedback.json) · [失败与修正](validation/learning-feedback/CASE.md) | [配置](examples/cart-shipping.json) · [独立上手记录](validation/independent-onboarding/CASE.md) |

视频是机制演示。城市用水不是实测水务模型；另外两例是虚构算例，不是学习效果或真实订单实验。`replacement-check.json` 是同题材的四项替换测试，不另算第四题材。

## 快速开始

下载本仓库 ZIP 并解压，进入同时含有 `render.py`、`requirements.txt` 和 `scripts/` 的目录。需要本机 **Python 3.11 或 3.12**，以及 PATH 中的 **ffmpeg、ffprobe**。首次安装 Python 依赖需要网络；第一次使用建议按 [逐步运行说明](START-HERE.md) 操作。

macOS/Linux：

```sh
python3 scripts/setup_env.py
.venv/bin/python scripts/doctor.py
.venv/bin/python render.py check --config examples/cart-shipping.json
.venv/bin/python render.py preview --config examples/cart-shipping.json --out output/my-preview
.venv/bin/python render.py render --config examples/cart-shipping.json --out output/my-cart
.venv/bin/python render.py verify --out output/my-cart
```

Windows PowerShell 用 `py scripts/setup_env.py`，其余命令将 `.venv/bin/python` 换为 `.\.venv\Scripts\python.exe`。Windows/Linux 命令待实际验证。

`setup_env.py` 会寻找合适的解释器、建立新 `.venv` 并安装固定依赖；不会安装 Python 或 FFmpeg，也不会覆盖现有环境。已有环境时从 `doctor.py` 开始。报错先按 [故障表](START-HERE.md) 处理。

成功后先看 `output/my-preview/preview-contact.jpg`，再播放 `output/my-cart/video.mp4`；`verify` 应返回 `passed: true`。渲染目录必须为空，再跑换一个目录名。

## 换题与验收

复制 `examples/cart-shipping.json` 到同目录的新文件。先写清“谁接收什么反馈、改变哪一步、下一次怎样检查”，再修改文字、对象、字体与时间轴。[配置参考](CONFIGURATION.md) · [闭环字段与检查](LEARNING-LOOP.md)

运行 `check → preview → render → verify`，再人工完整观看。安全区检查不会发现所有文字压线；[真实前后对比](validation/independent-onboarding/LAYOUT.md)展示了这种失败。素材路径相对于 JSON 所在目录，配置位置改变时必须一起调整。

## 能力边界与下一步

当前支持 16:9、1920×1080 设计坐标、瓶颈和单运动卡闭环；使用二维图层、阴影与局部波纹。不包含真实三维、流体、任意关系自动生成、自动避让、旁白或通用视频编辑器。[完整边界](LIMITATIONS.md)

优先完善跨系统复跑与真实新手试用，再依据失败证据扩展关系结构。新关系必须附一个新题材、旧题材回归与人工观看记录。[贡献指南](CONTRIBUTING.md) · [规则表](RULES.md) · [验证记录](VALIDATION.md) · [变更记录](CHANGELOG.md)

## 特别致谢

**特别感谢大冰老师提供《画风包升级套件》及关键方法支持。没有老师的帮助，我们无法把最初的画风拆解推进到今天这一步。** 换题验证、验收闭环、规则证据与持续复验，帮助我们将分析落实为可以运行、检查和维护的模板。我们希望通过非商用公开分享，把学到的方法与实践中的失败、修正一起分享出去。详见 [贡献与致谢](CREDITS.md)。

方法支持：[大冰](https://github.com/dabingfy-dot)<br>
老师的开源项目：[一人成队 · Solo to Team](https://github.com/dabingfy-dot/solo-to-team-skills#%E4%B8%80%E4%BA%BA%E6%88%90%E9%98%9F--solo-to-team)。

项目发起与维护：**张怀森（大冰的小屋）**。[小屋介绍与门店地址](XIAOWU.md)。代码、配置、说明与检查由 AI 助手辅助制作。

## 来源与许可

视觉研究起点是 Nikita / @fluxxrider 的《The Last Boring Slide》。这是独立研究与实现，原作者并未被标注为本项目参与者或背书方；原作代码、截图、字体与音轨均不随包分发。

项目自有代码与配置采用 **PolyForm Noncommercial 1.0.0**；原创说明和示例媒体采用 **CC BY-NC 4.0**，均限于贡献者可授权权利。[非商用许可说明](LICENSING.md) · [许可范围](LICENSE)。思源黑体独立遵循 [OFL 1.1](assets/fonts/SourceHanSans-LICENSE.txt)。城市底图为本项目生成素材，水声为程序合成，另两例为程序图形。[素材来源与第三方声明](NOTICE.md) · [逐文件素材清单](ASSETS.json)
