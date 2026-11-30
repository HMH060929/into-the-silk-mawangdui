# 《一帛入梦》唯一正式项目

本文件所在外层目录是唯一项目根目录。正式入口固定为根目录 `index.html`。
只在这里的 `index.html`、`css/`、`html/`、`assets/`、`fonts/` 中修改网站。
`打开网站.html` 只是跳转到同目录 `index.html` 的便捷入口。

不得递归查找任意 `index.html` 后选作项目，不得在根目录下再建立另一套“一帛入梦”项目。
`backups/` 中的源项目、压缩包和元数据仅用于恢复，不是运行或编辑目录。
`reference/videos/`、`reference/screenshots/` 只供分析，不是网站展示素材。
`docs/交付检查/` 是历史检查证据，其中的旧脚本可能使用已失效的目录假设，不要执行它们修改网站。
`docs/目录整理/organize-once.ps1` 是已完成的一次性整理记录，不要重复运行。

保留现有 `css/`、`html/realms/`、`html/decode/`、`assets/`、`fonts/` 相对结构。
从此外层目录启动 VS Code Live Server，默认地址 `http://127.0.0.1:8766/`。
只读路径检查：`python docs/目录整理/check_project.py --output docs/目录整理/最新路径检查.json`。
不要对备份目录运行整理、改版、格式化或批量替换。

2026-11-29 本轮仅完成目录整理，不包含下一阶段视觉、交互、内容或动画修改。
