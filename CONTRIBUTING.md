# 贡献指南

[简体中文](CONTRIBUTING.md) | [English](CONTRIBUTING.en.md)

欢迎提交新题材、复跑报告、失败案例、文档改进或引擎修正。先说明具体问题、修改后的行为，以及你实际核到哪一步。文案纠错不需要为通过而增加测试。

## 本地开发

按 [START-HERE.md](START-HERE.md) 准备 Python 3.11/3.12 与 FFmpeg。运行：

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/smoke.py
.venv/bin/python scripts/public_audit.py
```

smoke 是短片工程检查，不替代正式题材全长观看。修改引擎时运行受影响题材的 check、preview、render、verify；不要改写随包历史输出。新输出放到 `output/my-*`。

## 新题材怎么提交

1. 写一句关系句，选适合的关系结构。解释反馈导致什么改变，或瓶颈怎样影响末端。
2. 在 examples 中添加配置；素材使用相对路径，来源、作者、许可和指纹记录到 ASSETS.json。不要提交未获授权的原作截图、系统字体、用户订单或私人对话。
3. 附开头、转场中态、主体变化、结尾的预览；完整播放最终 MP4。记录观察者、时间点、看到的问题与尚未检查的项目。
4. 保存真实失败和修正。复用已有关系不算新增拓扑；静帧完成不写成视频验收。
5. 若要正式随包分发，在 release.json 登记 output 子目录，更新公开文件清单 public-files.json、首页展示、素材清单和发布记录。不要把整个输出目录直接提交。

## 规则和兼容性

规则维护源为 [rule-registry.json](rule-registry.json)。更新案例证据后运行 `python scripts/sync_rules.py`，提交生成的 RULES.md。保留“仍未证明”的范围。新增关系应保留旧分支，增加对应契约与旧题材回归；不为一次失败而制定没有依据的普遍阈值。

Python 依赖版本、字体、FFmpeg 或渲染器变化后，复验受影响部分，记录实际环境。包版本与引擎版本分别维护。原始媒体作为历史证据；新渲染使用新目录和新哈希。

## 提交与许可

提交贡献前，请确认你有权按对应范围授权：代码与配置采用 PolyForm Noncommercial 1.0.0，原创文档及媒体采用 CC BY-NC 4.0。贡献者保留自己的权利；提交即表示同意按对应许可纳入项目。第三方素材须保留独立许可，不能被项目许可覆盖。详见 [许可说明](LICENSING.md)。说明 AI 辅助和生成素材的来源；署名应对应实际贡献，不自动暗示任何人的背书。

提交前检查 git diff 与待发布清单。删除个人路径、邮箱、账号凭据、内部聊天和临时环境清单；不要只靠 .gitignore。检查工具不能证明所有隐私风险都不存在。发现泄露时不要在公开 issue 再贴秘密，按 [SECURITY.md](SECURITY.md) 处理。

PR 请带上问题、变化、验证命令与实际结果、样片/失败位置、许可与剩余限制。远端 CI 尚未执行时照实注明，不写“全平台通过”。

## 双语说明与门店资料

修改访客说明时请同步对应英文页，保留双向语言切换入口。门店地址调整时，一并更新 XIAOWU.md、XIAOWU.en.md 和 xiaowu-stores.json，附日期与门店公开来源。英文门店名称仅作阅读辅助，中文地址保留来源文字。
