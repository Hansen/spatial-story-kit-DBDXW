# 发布维护说明

对外名称：小屋有画 DBDXW。GitHub 仓库名保持 spatial-story-kit-DBDXW。

已按用户要求创建同名 GitHub 私有仓库，用 PR 提供首版审核；尚未公开仓库或发布 GitHub Release。仓库名称已确认为 spatial-story-kit-DBDXW；首个标签建议 v0.2.1。

## 发布前

1. 阅读首页、PROJECT、CREDITS、LICENSING 与 NOTICE，确认公开名称、定位、署名和许可范围。
2. 按 CONTRIBUTING 运行测试、smoke、public_audit；完整播放有改动的样片。
3. 检查 public-files.json，只列明确准许公开的文件。新增文件需人工登记；不要自动扫描整个工作区生成发布清单。
4. 若更改素材，更新 ASSETS.json 的来源、许可、尺寸与 SHA-256；规则变化更新 registry 并生成 RULES。
5. 运行 `python scripts/package.py --out ../spatial-story-kit-DBDXW-v0.2.1-public.zip`。输出路径必须在工程外且不存在。打包器检查白名单、文档引用、素材哈希，再对 ZIP 的 CRC 与逐文件 SHA-256 复核。
6. 解压到新目录复核校验清单并运行 doctor、测试与一次渲染。校验文件属于发布 ZIP，不必提交可过期的 checksums.json 到 Git。

## 远端发布时

用户已授权上传私有仓库并创建审核 PR；只有用户看过预览并明确确认后，才可合并、公开仓库和发布首版。GitHub Topics 尚未设置，Git 标签尚未创建；v0.2.1 只是候选版本。不要使用 `open-source` 或 `mit-license` 作为本项目标签。

私有仓库为 Hansen/spatial-story-kit-DBDXW。从已审查的当前文件白名单建立干净 Git 历史：main 只放审核说明，codex/first-public-review 提交完整候选包，用 Draft PR 供用户预览。用户确认后再合并并公开同一个仓库，保持名称和链接不变。当前本地开发历史含未发布的 MIT 草稿，不能直接推送现有分支或历史标签。不要推送上层研究目录、内部旧包或私人日志。Git 只添加 public-files.json 列出的文件；检查暂存区与清单完全一致。

运行远端 CI，实际通过后才在发布说明注明对应系统通过。以 RELEASE-NOTES.md 为 Release 草稿，附经过校验的 ZIP 与 SHA256SUMS.txt。确认远端首页三张图片与媒体链接可访问，再宣布发布成功。GitHub Pages 为可选项；index.html 已可本地打开，但本次没有启用托管。

本地发布验证结果见 VALIDATION.md。名称变化不需要重做样片，但需更新仓库文档与归档名称，并重新检查和打包。
