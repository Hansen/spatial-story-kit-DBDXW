# 发布维护说明

对外名称：小屋有画 DBDXW。GitHub 仓库名保持 spatial-story-kit-DBDXW。

v0.2.1 经项目发起者预览确认，授权合并 PR #1、公开仓库并发布首版。版本入口：https://github.com/Hansen/spatial-story-kit-DBDXW/releases/tag/v0.2.1。

## 后续版本发布前

1. 阅读首页、PROJECT、CREDITS、LICENSING 与 NOTICE，确认名称、定位、署名和非商用许可范围。
2. 按 CONTRIBUTING 运行受改动影响的检查；代码或环境变化时运行测试和 smoke，完整播放有改动的样片。同一版本、同一文件的有效证据可以复用，注明来源。
3. 检查 public-files.json，只列明确准许公开的文件。新增文件需人工登记；不要扫描整个工作区直接生成发布清单。
4. 若更改素材，更新 ASSETS.json 的来源、许可、尺寸与 SHA-256；规则变化更新 registry 并生成 RULES。
5. 从待发布的准确提交运行 `python scripts/package.py --out ../spatial-story-kit-DBDXW-v0.2.1-public.zip`。按新版本更改文件名，输出路径必须在工程外且不存在。
6. 核对 ZIP 的 CRC、全部文件 SHA-256、白名单一致性和与发布提交的字节一致性。随附件提供校验文件及验证报告；checksums.json 属于发布 ZIP，不提交可过期副本到 Git。

## 仓库与版本

公开仓库只保留已审查的干净历史。不要推送上层研究目录、内部旧包、含未发布 MIT 草稿的本地开发历史或私人日志；只推送指定分支，不使用 `git push --all`。Git 只添加 public-files.json 中的文件。

发布标签须指向实际核验的提交。先准备 Draft Release 和附件，确认完整后再发布；每次发布需有相应授权。远端 CI 以对应提交的实际结果为准，不能用本地检查代替。发布后核对公开首页、双语入口、三条媒体入口与附件下载。上传辅助分支不进入正式文件树，使用后清理。

GitHub Topics 不会自动设置；不要使用 `open-source` 或 `mit-license` 描述本项目的非商用授权。GitHub Pages 为可选项，本次首版未启用；index.html / index.en.html 可下载后在本地浏览器打开。

既有验证及其边界见 VALIDATION.md。改名或排版调整不需要重新渲染未改动的样片，但须重新检查页面、文档链接及最终发布包。
