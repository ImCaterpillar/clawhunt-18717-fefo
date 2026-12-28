#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); WS="$ROOT/workspace"; PG_BIN=${PG_BIN:-$(dirname "$(command -v postgres || true)")}; : "${PG_BIN:=/tmp/pg16/bin}"
for x in initdb pg_ctl postgres; do test -x "$PG_BIN/$x" || { echo "missing $PG_BIN/$x" >&2; exit 2; }; done
TMP=$(mktemp -d); trap '"$PG_BIN/pg_ctl" -D "$TMP/data" -m immediate stop >/dev/null 2>&1 || true; rm -rf "$TMP"' EXIT
"$PG_BIN/initdb" -D "$TMP/data" -A trust --no-locale >/dev/null
"$PG_BIN/pg_ctl" -D "$TMP/data" -o "-p 55432 -k $TMP" -w start >/dev/null
PYTHON_BIN=${FEFO_PYTHON:-python}
export PATH="$(dirname "$PYTHON_BIN"):$PATH"
export PYTHONPATH="$WS" DJANGO_SETTINGS_MODULE=config.settings DATABASE_URL="postgresql://$(whoami)@127.0.0.1:55432/postgres"
cd "$WS"; "$PYTHON_BIN" manage.py migrate --noinput >/dev/null
"$PYTHON_BIN" "$ROOT/assets/generate_seed.py" | tee "$ROOT/evidence/seed.json"
"$PYTHON_BIN" -c "import django; django.setup(); from wms.models import Tenant,Warehouse,SKU,Batch; assert (Tenant.objects.count(),Warehouse.objects.count(),SKU.objects.count(),Batch.objects.count())==(3,12,60,1800); print('starter_seed_counts=3,12,60,1800')"
"$PYTHON_BIN" manage.py test wms.tests reservations.tests -v 1
# Reference snapshot is tested in a fresh database using the same migrations and seed.
export PYTHONPATH="$ROOT/reference"; cd "$ROOT/reference"; "$PYTHON_BIN" manage.py migrate --noinput >/dev/null
"$PYTHON_BIN" "$ROOT/assets/generate_seed.py" >/dev/null
"$PYTHON_BIN" manage.py test wms.tests reservations.tests -v 1
"$PYTHON_BIN" concurrency_check.py | tee "$ROOT/evidence/concurrency.json"
"$PYTHON_BIN" "$ROOT/rubric/verify.py" --target "$ROOT/reference" --suite regression --out "$ROOT/evidence/regression.json"
"$PYTHON_BIN" "$ROOT/rubric/verify.py" --target "$ROOT/reference" --patch "$ROOT/solution/reference.patch" --suite oracle --out "$ROOT/evidence/oracle.json"
"$PYTHON_BIN" "$ROOT/rubric/mutation_runner.py" | tee "$ROOT/evidence/mutants.json"
"$PYTHON_BIN" "$ROOT/rubric/verify.py" --target "$ROOT/reference" --suite mutants --count 10 --out "$ROOT/evidence/mutants-summary.json"
echo VERIFY_ALL=PASS
