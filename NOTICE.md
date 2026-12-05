# 素材、依赖与许可说明

本项目参考 Nikita / @fluxxrider 的 [The Last Boring Slide](https://claude.ai/artifact/Cy2d8Vn63CnzCtonA1LSah) 开展设计研究；原网页代码、截图、内嵌字体和音轨没有纳入公开包。大冰老师的方法贡献见 [CREDITS.md](CREDITS.md)，升级套件原文与脚本也没有分发。

## 项目内容

项目自有代码和配置采用 PolyForm Noncommercial 1.0.0；原创说明、程序图形、程序合成水声和示例媒体采用 CC BY-NC 4.0。授权仅覆盖贡献者持有的可授权权利，不扩展到第三方原作、字体、品牌或其他人的权利。范围见 [LICENSE](LICENSE)，使用说明见 [LICENSING.md](LICENSING.md)。

| 内容 | 来源 | 分发说明 |
|---|---|---|
| assets/city-water.png | 本项目此前使用 OpenAI 图像生成工具生成并去字的底图 | 随包提供，适用上述项目权利范围；不是原作截图 |
| assets/water-ambience.m4a | 本项目用 NumPy 程序合成 | 项目 CC BY-NC 4.0；没有引用原作音轨或第三方音乐 |
| 学习反馈、购物车图形与文案 | 本项目代码和 JSON 参数生成，AI 助手辅助编写 | 项目 CC BY-NC 4.0；算例虚构，无新增外部图片或声音 |
| 三条 MP4、联系表、抽样帧与失败图 | 上述素材、字体和渲染器的输出 | 项目自有部分适用 CC BY-NC 4.0；字体文件仍单独遵守 OFL |
| assets/fonts/SourceHanSansSC-Light.otf、Regular.otf | Adobe 官方思源黑体，Version 2.005，未修改 | SIL Open Font License 1.1，保留版权与许可原文 |

生成素材不等于公共领域，也不保证独占性、可版权性或对所有用途的权利清理。OpenAI 条款对用户与 OpenAI 之间的输出权利作出约定，但不能代替具体第三方权利判断；参见 [OpenAI Terms of Use](https://openai.com/policies/terms-of-use/)。使用者加入自己的图像、商标、声音、人物或数据时应重新登记来源与许可。

## 字体核对

来源：[Adobe Source Han Sans 官方仓库](https://github.com/adobe-fonts/source-han-sans/tree/release/OTF/SimplifiedChinese)；[官方 OFL 文本](https://github.com/adobe-fonts/source-han-sans/blob/release/LICENSE.txt)。核对日期：2026-12-05。

本地两款字体的 Git blob SHA-1 与官方 release 分支对应文件一致：Light 为 `ebb1728e667b801619925e6adeabfbfaa5ed1aa1`，Regular 为 `8113ad53da18b6a08b133c6c460ae1d818a0f865`。逐文件 SHA-256 见 [ASSETS.json](ASSETS.json)。保留的 [字体许可原文](assets/fonts/SourceHanSans-LICENSE.txt)适用于字体；项目的非商用许可不会将字体重新授权。OFL 允许按条件打包分发，使用字体生成的文档不因使用字体而必须采用 OFL。

没有打包 MiSans、macOS 系统字体或 MiSans 许可 PDF。自带字体的选用由使用者核对其许可；local-fonts 不进入发布包。

## 运行依赖（不随包分发其安装文件）

| 依赖 | 本包固定或实测版本 | 许可信息与来源 |
|---|---|---|
| Pillow | 13.0.0 | 安装包元数据声明 MIT-CMU；见 [Pillow](https://github.com/python-pillow/Pillow) |
| NumPy | 2.3.5 | 主项目 BSD 3-Clause；二进制 wheel 可附额外库许可，见 [NumPy](https://github.com/numpy/numpy) |
| fontTools | 4.61.1 | MIT；见 [fontTools](https://github.com/fonttools/fonttools) |
| FFmpeg / ffprobe | 实测 9.0.2，外部安装 | 编译选项会影响 LGPL/GPL 范围，见 [FFmpeg 许可说明](https://ffmpeg.org/legal.html) |
| Python | 实测 3.11 / 3.12 | 使用者自行安装，见 [Python 许可](https://docs.python.org/3/license.html) |

本包提供 requirements.txt，首次由包管理器安装依赖；不附 Python、FFmpeg、wheel、虚拟环境或原始升级套件。素材检查记录的是本包的来源、指纹和分发边界，不构成对任意未来用途的法律保证。
