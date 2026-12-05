# 配置参考

## 修改一个自己的版本

先复制 `examples/city-water.json` 为同目录下的 `my-water.json`，修改后执行：

```sh
.venv/bin/python render.py check --config examples/my-water.json
.venv/bin/python render.py preview --config examples/my-water.json --out output/my-preview
.venv/bin/python render.py render --config examples/my-water.json --out output/my-water
.venv/bin/python render.py verify --out output/my-water
```

配置内所有位置使用 **1920×1080 设计坐标**。改成 1280×720 输出时，位置和字号不需要跟着缩小。当前仅支持 16:9，竖屏不能通过只改宽高实现。

| 想修改什么 | JSON 字段 | 修改后注意什么 |
|---|---|---|
| 文案 | `texts[].text` | 一条对应一行；中文长标题拆成两条。过长会报错，不会悄悄裁切 |
| 字号、位置、颜色 | `texts[].size / xy / color` | `color` 可以填 palette 中的名字或十六进制色值 |
| 字体 | `fonts.title/body.file`、`index` | 使用相对路径；TTF/OTF，或 TTC 指定 index；缺字会明确报错 |
| 场景底图 | `scene.plate` | 换图后同步调整路径、对象锚点、动画区域。底图会缩放到设计画布，建议 16:9 |
| 独立对象 | `scene.objects[].shapes` | 可画多边形、矩形、椭圆，或放透明 PNG；按数组顺序叠放 |
| 对象指示点 | `scene.objects[].anchor` | 影响标注引线；移动对象后要同步移动锚点 |
| 对象标注 | `texts[].object / offset / clamp` | 引线跟随镜头，文字保持屏幕层。`clamp=true` 限制文字留在安全区 |
| 平面到空间的对应关系 | `scene.flat_path / path / bottleneck_index` | 两条路径点数须一致，按同一方向排序；窄口索引从 0 开始 |
| 局部波纹 | `scene.surface.regions / ripples` | 区域外不改变像素。可清空 regions，或设 strength=0 关闭 |
| 片长与节奏 | `timeline`、`texts[].at / fade` | 时间都是秒；片长×fps 必须为整数，所有区间不得超过片长 |
| 运镜 | `timeline.camera` | `view=[缩放倍数,中心x,中心y]`；关键帧覆盖 0 到片长，不能露出底图边缘 |
| 输出规格 | `output.width/height/fps/crf` | 偶数尺寸、16:9；CRF 越小质量通常越高、文件越大 |
| 声音 | `audio.mode/file/volume/fade_in/fade_out` | file 模式按片长循环/截断并淡出；新题材应换合适声音；none 模式无音轨 |
| 抽样位置 | `qa.sample_times` | 建议使用帧时间点，且不晚于 `片长 - 1/fps`；包括开场、转场中间、主体、末端、结尾 |

### 对象替换的实际边界

原城市用水的水库、管道和建筑烘焙在一张场景图里，**只改 name 或 anchor 不会改变它们的外形**。有两种做法：

1. 用自己的整张无字场景图替换 `scene.plate`，重新指定路径、锚点和水面区域。
2. 将 `scene.plate` 设为 `null`，使用独立图形或透明图片组装场景。`replacement-check.json` 就是这种可运行示例：方形储水箱、闸门和接收池都由配置绘制，实际替换了原底图。

图形格式：

```json
{"type":"rectangle","box":[760,240,1190,390],"radius":8,"fill":"tank"}
{"type":"ellipse","box":[760,160,1190,240],"fill":"water"}
{"type":"polygon","points":[[760,240],[870,160],[1300,160],[1190,240]],"fill":"shadow"}
{"type":"image","file":"../assets/my-tank.png","xywh":[760,160,540,230],"fill":"paper"}
```

图片使用完整 RGBA 透明度；`xywh` 表示左上角 x/y 与宽/高。image 类型的 fill 为占位颜色字段，不参与合成。锚点、图形坐标、路径是分别可编辑的，不会自动理解新图片里的物体。需要用预览确认它们对齐。

### 时间轴各段

- `plate_in/out`：空间底图出现与退出。
- `morph_in/out`：平面路径变为空间路径，以及原路返回。
- `line_out/in`：关系线在主体场景中淡出、结尾再次出现。
- `camera`：按绝对秒数设置镜头关键帧，中间使用平滑插值。
- `texts[].at=[开始,结束]`，`fade=[淡入时长,淡出时长]`。开始包含、结束不包含；0 表示不淡入或不淡出。

修改片长不会自动拉伸其他参数，避免悄悄改变阅读节奏。需要一起修改相应区间、镜头、文字和抽样时间。24 秒替换示例已经给出完整配置。

### 使用自己已有的 MiSans

从[小米官方页](https://hyperos.mi.com/font/download)获取并按其许可使用字体，放入 `local-fonts/MiSans-Light.ttf`，将配置的 `fonts.title.file` 改为 `../local-fonts/MiSans-Light.ttf`。该目录被 git 忽略；公开包不附带 MiSans 字体，也不附带 macOS 系统字体。模板的标题字号是起点，换字体后仍要执行 check 和 preview。

## 复跑替换验证

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python render.py render --config examples/replacement-check.json --out output/my-replacement
.venv/bin/python render.py verify --out output/my-replacement
```

验证版把四类设置一起改动：新文案、独立图形对象、Light/Regular 字体互换、30 秒改为 24 秒；输出 1280×720、24fps。它证明接口能替换并输出，**仍属于同一城市用水题材，不算第二题材的风格验证**。

## 自动检查与人工验收

第二题材的运行、字段和人工检查见 [闭环使用说明](LEARNING-LOOP.md)。不要用旧水面或窄口模板承载所有新关系。闭环样片主动采用无声设计；将其当作带旁白成片时，需要另行制作与听审音轨。

自动部分：字体缺字、每帧文字边界、镜头边界、时间区间、素材存在性、最终帧数、分辨率、帧率、时长、音轨、全片解码。每次输出记录配置、引擎和素材 SHA-256。

人工部分：打开最终视频从头到尾播放；查看 `decoded-contact.jpg`，重点检查转场中态、对象和引线对齐、中文可读性、末端水面持续存在、结尾回扣。声音需要真实听审。机器报告不自动给出“审美通过”“用户验收”或“独立使用验证通过”。

`verify` 不需要原工程素材，直接核对输出目录中的 MP4 与渲染报告。配置快照用于取证；要重渲染仍使用原 `examples/` 配置，或按相对路径带齐资产。


## 末尾抽帧边界

`qa.sample_times` 虽然允许小于片长的时间，FFmpeg 在最后一帧之后寻找下一帧时仍可能没有图像可取。低帧率或压缩片长时尤其明显。将抽样时间落到实际帧点，并限制在 `duration - 1/fps` 以内；首发 smoke 已按此处理。当前引擎尚未自动归一化这一边界。
