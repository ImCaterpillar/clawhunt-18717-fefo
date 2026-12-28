# ClawHunt #18717 交付清单

这是基于正式项目脱敏处理并获得授权的 Django + PostgreSQL 功能开发题包。仓库内全部业务名称、SKU、租户、仓库、批次和数据均为虚构或合成内容，未包含生产数据、有效凭证或个人信息。

## 交付内容

- `TASK.md` 与 `BRIEF.md` 记录题面、四轮业务反馈和验收边界。
- `workspace/` 是可运行的 Django 5.1.4 + PostgreSQL 16 起始工程，包含旧商品、仓库、批次查询模块和预留中心骨架。
- `reference/` 是参考实现，`solution/reference.patch` 给出起始工程到参考实现的差异。
- `rubric/verify.py` 是独立评分器，`scripts/verify-all.sh` 在临时 PostgreSQL 集群中复验迁移、种子、回归、并发和负例。
- `assets/generate_seed.py` 以固定输入生成 3 个租户、12 个仓、60 个 SKU、1800 个带效期批次。
- `evidence/` 保存运行命令、环境、哈希、种子数量、并发结果和变异结果。

## 五条验收对应与复验

1. **完整题包**。`TASK.md`、`workspace/`、`reference/`、`rubric/verify.py` 和 `scripts/verify-all.sh` 齐全。运行 `FEFO_PYTHON=/path/to/python3.12 PG_BIN=/path/to/postgresql16/bin bash scripts/verify-all.sh`，预期最后输出 `VERIFY_ALL=PASS`。
2. **独立启动和稳定复现**。`scripts/verify-all.sh` 每次创建独立 Unix socket PostgreSQL 临时集群，执行迁移和固定种子，再检查健康状态和数据计数。预期 3 个租户、12 个仓、60 个 SKU、1800 个批次，连续冷启动均可完成，不依赖客户系统或外部 API。
3. **独立 verifier 覆盖功能、回归和正确性**。`rubric/verify.py` 与 `workspace/wms/tests/` 检查 FEFO 跨仓拆批、过期批次剔除、部分释放、出库核销、超时释放、幂等、防超卖、租户隔离、旧接口回归和 outbox 事件。运行 `python3 run_tests.py` 或上述 `verify-all.sh`，预期起始工程回归 2 项通过、参考实现 7 项通过，`evidence/concurrency.json` 记录 32 线程并发结果。
4. **拒绝不完整实现并接受不同正确实现**。`evidence/mutants.json` 记录 10 个故意缺锁、漏租户过滤、错误幂等、错误释放和错误事件的变异均被捕获。预期 `caught=10`，并发记录 `parallel_32_success=32`、`same_key_50_reservations=1`。评分只要求 API 契约、数据库不变量和 outbox 结果，不限定行锁或条件更新的具体实现。
5. **来源与授权**。`SOURCE.md`、`LICENSES.md` 和本清单说明源码为原创脱敏构建，数据为虚构合成，第三方依赖许可证已列明，授权覆盖 AI 训练、评测与改写。

## 实测记录

2026-12-28 macOS ARM64，Python 3.12.8，PostgreSQL 16.4，执行 `FEFO_PYTHON=/tmp/fefo18717-venv/bin/python PG_BIN=/tmp/pg16/bin run_tests.py`，`evidence/run_record.json` 记录 `VERIFY_ALL=PASS`。机器环境不打包，交付包不含虚拟环境或数据库目录。
