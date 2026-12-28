# 技术与验收要求

- Python 3.12
- Django 5.1.4
- Django REST Framework 3.15.2
- PostgreSQL 16
- psycopg 3.2.3
- Pytest 8.3.4

## 接口

- `GET /api/health` 返回 `{"status":"ok","database":"ok"}`。
- `GET /api/wms/tenants/<tenant_id>/skus/<sku_id>/batches` 返回未删除批次及可用量。
- `POST /api/reservations` 请求体 `tenant_id`、`sku_id`、`quantity`、`idempotency_key`，按 FEFO 返回 reservation、状态和 lines。
- `POST /api/reservations/<id>/release` 请求体可选 `quantity`，默认释放全部剩余量。
- `POST /api/reservations/<id>/fulfill` 请求体可选 `quantity`，默认核销全部剩余量。

## 不变量

1. `available_qty >= 0`，`reserved_qty >= 0`，且两者之和等于批次期初数量减去已核销量。
2. 只在 `expires_at > now()` 的批次中分配，按效期、批次号排序。
3. 同一租户的 `(tenant_id, idempotency_key)` 唯一。相同键和请求摘要重放原预留，不再扣量。相同键但参数不同返回 409。
4. 所有预留、释放、核销事件写入 `OutboxEvent`，事件序列唯一且不允许物理删除。
5. 每个查询和写操作必须带租户过滤。
