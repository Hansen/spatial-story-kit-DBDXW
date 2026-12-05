# 运行与修改学习反馈循环

这是第二题材的 34 秒、1920×1080、24fps **无声验证片**。练习卡 01 先给出故意错误的 `8 × 7 = 54`，收到分组核对的提示，显示 `8 × 5 + 8 × 2` 与 `40 + 16 = 56`，最后带着修正回到原题。演示的是闭环过程，不是学习效果实验，也没有验证换一道题后的学习迁移。

## 运行

先按 [START-HERE.md](START-HERE.md) 建立 Python 3.11/3.12 环境、安装 requirements.txt 与 FFmpeg。在模板目录执行：

```sh
.venv/bin/python render.py check --config examples/learning-feedback.json
.venv/bin/python render.py preview --config examples/learning-feedback.json --out output/my-loop-preview
.venv/bin/python render.py render --config examples/learning-feedback.json --out output/my-loop
.venv/bin/python render.py verify --out output/my-loop
.venv/bin/python -m unittest discover -s tests -v
```

成功后在 `output/my-loop/` 看 `video.mp4`、`verification.json` 和 `decoded-contact.jpg`。输出目录必须为空；随包的 `output/learning-feedback/` 是本次证据，复跑请用上面的新名字。PowerShell 将 `.venv/bin/python` 换成 `.\.venv\Scripts\python.exe`。

## 闭环字段

复制 `examples/learning-feedback.json`，在副本里替换。所有时间为秒，所有坐标仍用 1920×1080 设计坐标。旧配置不写 relation 时默认为瓶颈，不需要迁移。

| 字段 | 含义与约束 |
|---|---|
| `scene.relation="loop"` | 选择闭环，不再执行窄口变细或中段关系线淡出 |
| `scene.path / flat_path` | 空间/平面路径；点数相同，至少 4 点，首尾坐标相同。点序决定箭头方向。路径本身没有教学含义，含义由文案与动作建立 |
| `scene.objects` | 静态站点由 shapes 绘制；样片有 4 个站点和 1 张运动卡。不要把对象名字当成自动替换外观 |
| `scene.token.object` | 唯一运动卡片对应的对象 id |
| 对应对象的 `motion` | `[{"time":0,"xy":[510,640]},…]`；首尾覆盖全片，时间严格递增。以平滑插值连接每段；插入相同坐标的关键帧即可停留 |
| `scene.token.size` | 卡片宽高；卡片及卡内文字在屏幕坐标中保持尺寸，锚点跟随场景/镜头。没有绕轴旋转、透视缩放 |
| `scene.token.states` | `[{"time":0,"id":"attempt","color":"muted"},…]`；到达时间时改变色条/圆点。文字内容另由 texts 控制，不能只变颜色表示修正 |
| `texts[].object / offset` | 卡内文字引用同一 token 对象；offset 相对卡片中心。预检同时核对画布与卡片内边界 |
| `texts[].leader=false` | 卡内文字不画引线。其他标注仍可使用原引线功能 |
| `texts[].at / fade` | 本例状态文字连续覆盖全片，切换时直接替换；移动途中不清空正文。修改时间须同时改 motion、states、texts |
| `timeline.plate_in/out` | 静态站点出现/退出；运动卡不随场景淡出，以便保留同一对象的回扣 |
| `timeline.morph_in/out` | 关系线展开与收拢；闭环中段始终保留 |
| `timeline.line_out/in` | v1 配置契约保留，并参与阶段先后检查；loop 模式不以它们隐藏线条 |
| `audio.mode="none"` | 本例没有音轨；不沿用城市用水的水声 |

闭环目前只有一张运动卡。station、token、路径各自可编辑，不会自动吸附或自动避让；需要通过预览和播放确认相互对齐。缩短片长时一起改时长、运动/状态/镜头关键帧、全部文字区间和抽样时间；系统不会自动压缩阅读时间。

## 验收一个新闭环

先写下：**谁接收什么反馈，改变了哪一步，下一次如何检查变化？** 如果回答只有“循环了一圈”，还没有完成内容设计。

1. 看反馈出现前、提示出现、修改过程、重试结果四个节点。必须可指出前后发生的具体变化。
2. 看卡片移动的中间态；id、卡片与文字都应连续。自动测试检查本例每帧有且只有一条主内容；它不会自动理解新题材。
3. 看回到开头的同一位置/同一对象时，是否保留修正结果。不能靠结尾口号代替过程。
4. 看箭头和文字是否遮挡，标题是否留够阅读时间；安全区检查不检查文字之间、文字与线之间的相交。
5. 打开最终 MP4 播放，执行 verify。记录观察者与范围；自动通过、作者自查、用户验收、独立使用分开记。

## 维护

本模板的跨题材规则维护源是 `rule-registry.json`；运行 `python scripts/sync_rules.py` 更新 `RULES.md`。它是本包的案例记录，不会自动修改用户安装的画风 skill。每次修改规则都留下案例、失败时间点、旧实现/旧配置、修正后证据和仍未证明的范围。

新增关系时单独选择 relation 分支，补针对性契约与旧题材回归。不要修改历史输出或失败截图来制造一致。公开包保留 v0.1 渲染器供回归；两份旧配置各 7 个代表帧与旧引擎逐像素比较。四项替换案例的历史视频未随公开包分发，可由配置重新渲染。

v0.2.1 补充了 [独立上手案例](validation/independent-onboarding/CASE.md)：新助手在没有开发上下文、没有阅读引擎源码的情况下制作了 40 秒购物车缺陷修复示意，但仍需自己处理解释器与人工排版。字体与单卡闭环机制沿用，不据此声称新的关系拓扑已验证。具体 [压线修正示例](validation/independent-onboarding/LAYOUT.md) 供换题时对照。
