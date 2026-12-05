# v0.2.1 — 小屋有画 DBDXW 首个公开版本

小屋有画 DBDXW 将画风拆解推进为可换题、可重跑、可验收、可维护的空间叙事模板。首版包含城市用水、学习反馈循环、购物车缺陷修复三条样片，以及对应配置、素材、运行说明、失败修正和维护规则。

特别感谢大冰老师提供《画风包升级套件》及关键方法支持。没有老师的帮助，我们无法把最初的画风拆解推进到今天这一步。项目由张怀森（大冰的小屋）发起并组织制作与维护；我们希望把学到的方法、实际失败与修正一起分享给更多人。完整致谢与贡献说明见 [CREDITS.md](CREDITS.md)。

方法支持：[大冰](https://github.com/dabingfy-dot)<br>
老师的开源项目：[一人成队 · Solo to Team](https://github.com/dabingfy-dot/solo-to-team-skills#%E4%B8%80%E4%BA%BA%E6%88%90%E9%98%9F--solo-to-team)。

新增 [English overview](README.en.md) 与 [English gallery](index.en.html)，访客可选择中英文阅读；样片仍为中文。补充 [小屋介绍及提供的门店名单](XIAOWU.md)。

包版本 v0.2.1，渲染引擎 v0.2.0。当前只支持瓶颈和单卡闭环，局部 2.5D 表现；没有通用三维、自动避让或任意题材生成。已验证范围与本次发布检查见 VALIDATION.md。

首次使用：解压 ZIP，按 START-HERE.md 建立环境，执行 check、preview、render、verify，再观看视频。Python 固定依赖与可分发字体随工程登记；运行需要本地 FFmpeg。

项目源码公开、仅限非商用：代码与配置采用 PolyForm Noncommercial 1.0.0，原创文档及媒体采用 CC BY-NC 4.0；[许可说明](LICENSING.md) / [English](LICENSING.en.md)。思源黑体保持 OFL 1.1；生成素材和第三方权利范围见 NOTICE.md。升级套件原文件、原作素材、私人日志不分发。

发布日期：2026-12-06。标签 v0.2.1，附件包括完整 ZIP、SHA256SUMS.txt 和发布验证报告。

Ubuntu 上 Python 3.11 / 3.12 的自动检查已通过：依赖安装、环境诊断、每个环境 28 项测试、两类短片渲染、公开文件审计与规则一致性检查。完整样片与原验证版本保持相同文件；CI 不替代完整观看与听审。

## English

**小屋有画 DBDXW** is a toolkit for animated explanations that can be adapted to a new topic and rerun. Version 0.2.1 includes three example videos, editable configurations, bilingual visitor documentation, failure records and maintenance rules.

Special thanks to **Dabing / 大冰** for the upgrade kit and essential methodological support. Initiated and maintained by **Zhang Huaisen (Dabing’s Xiaowu / 张怀森（大冰的小屋）)**.

**Noncommercial use only:** code/configuration use PolyForm Noncommercial 1.0.0; original documentation/media use CC BY-NC 4.0; bundled fonts retain OFL 1.1. This is a source-available release. Start with the [English guide](START-HERE.en.md). Videos contain Chinese text; current relationships are bottlenecks and single-card loops.

Download the ZIP and check it against SHA256SUMS.txt. The verification report records the source commit and archive checks. Ubuntu CI passed with Python 3.11 and 3.12; Windows and general human-beginner usability are not established by this release.
