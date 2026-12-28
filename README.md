# #18717 FEFO 预留功能开发题

这是一个离线可复验的 Django + PostgreSQL 题包。全部业务名称和数据均为虚构，包不连接客户系统。

## 目录

- `workspace/` 起始工程，预留写接口返回 501，旧 WMS 查询可运行。
- `reference/` 参考实现快照，`solution/reference.patch` 是两者差异补丁。
- `rubric/verify.py` 独立评分器。
- `assets/generate_seed.py` 固定随机种子生成 3 个租户、12 个仓、60 个 SKU、1800 个批次。
- `scripts/verify-all.sh` 重建数据库并运行检查。

## 本机复验

需要 Python 3.12、PostgreSQL 16 和 Bash。没有 Docker 也可以使用本机 `initdb`、`pg_ctl` 和 `postgres`。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
FEFO_PYTHON=/path/to/python3.12 PG_BIN=/path/to/postgresql16/bin bash scripts/verify-all.sh
```

脚本为临时 Unix socket 数据库创建独立集群，迁移、种子、回归、参考补丁、并发和负例全部在新库中执行，结束后停止并删除临时实例。

## 已做本地复验

2026-12-28 在 macOS ARM64 用 PostgreSQL 16.4 和 Python 3.12.8 冷启动临时数据库复验。起始工程的 2 个回归测试通过，参考实现的 3 个测试通过，32 线程独立预留成功，50 次同幂等键并发只留下 1 张预留单。机器环境不随包交付，复验细节和哈希见 `evidence/run_record.json`。
