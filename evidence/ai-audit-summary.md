# 本地 AI 率检查记录

检查对象是本目录中实际准备交付的题包，包含 89 个文件，含源文件、Python 代码、迁移、JSON、Shell、Docker 配置、说明和复验记录。`inspect_files.py` 已运行，返回码 2，原因是 71 个 Python 文件被工具标为“格式未支持”，不是读取正文失败。已人工抽读 `TASK.md`、`README.md`、`SOURCE.md`、`requirements.md`、`workspace/`、`reference/`、`rubric/` 和 `scripts/`，未见提示词残片、模型自述、真实凭证、生产数据、隐藏页或占位链接。题包里的“AI 训练、评测与改写”只出现在权利说明，属于原题要求的披露。

本地实测证据由 `evidence/run_record.json`、`seed.json`、`regression.json`、`oracle.json`、`mutants.json`、`mutants-summary.json` 和 `concurrency.json` 保留。Python 虚拟环境、PostgreSQL 二进制和临时数据库均未纳入题包。
