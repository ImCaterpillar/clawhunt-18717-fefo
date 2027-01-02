# #18717 正式 V1 `scripts/verify-all.sh` 独立实跑记录

环境：macOS 27.2.1 arm64 · Python 3.12.16（虚拟环境）· Django 5.1.4 · psycopg 3.2.3 · PostgreSQL 16.4（便携二进制，由脚本 initdb/pg_ctl 起独立临时实例，端口 55432，跑完自动停止清理）
对象：正式 V1 `18717.zip`（SHA-256 `43084658e7845eaa3912c9501fdb6e52d44829e90b924658ba8771d9bcd9d5aa`）全新解压副本，未修改代码或脚本。
命令：`PG_BIN=<pg16/bin> FEFO_PYTHON=<venv/bin/python> bash scripts/verify-all.sh`
退出码：0，末尾输出 `VERIFY_ALL=PASS`。
实际结果：
- 种子计数 `{'tenants': 3, 'warehouses': 12, 'skus': 60, 'batches': 1800}`，`starter_seed_counts=3,12,60,1800`
- starter `Ran 2 tests ... OK`；reference 功能与回归 `Ran 7 tests ... OK`
- 并发 `{'parallel_32_success': 32, 'same_key_50_reservations': 1}`（32 并发全部成功，50 同幂等键仅落 1 单）
- 10 个代码变异全部拒绝：`mutants: 10, caught: 10`（各 returncode=1）
- regression / oracle 汇总 `score: 100`
