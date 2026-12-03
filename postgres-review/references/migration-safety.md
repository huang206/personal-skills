# Migration safety

How to judge a schema change before it runs against a table with data and
traffic. Adapted from the migration guide of `timescale/pg-aiguide`; this file
is licensed under the Apache License, Version 2.0 (`LICENSE.apache-2.0`, see
`NOTICE`).

## Classify every DDL statement

Answer three questions for each statement before writing the migration:

1. Does it rewrite the table or scan every row?
2. Which lock does it take, and does that lock block reads, writes, or both?
3. How long will it hold the lock on the real table?

An `access exclusive` lock blocks everything. Even a metadata-only statement
needs it briefly, and it must wait for every in-flight transaction on the table
to finish first.

## Lock classes

**Non-blocking: a brief `access exclusive` lock for metadata only, or a weaker lock**

| Operation | Notes |
| :--- | :--- |
| `add column` (nullable, no default) | Metadata only, no rewrite |
| `add column ... default <non-volatile>` | Metadata only since PostgreSQL 11: the default is evaluated once, at `alter table` time, and stored in the catalog, so every existing row returns that single value |
| `drop column` | Metadata only; space returns through vacuum over time |
| `set default`, `drop default` | Metadata only |
| `rename column`, `rename table` | Metadata only; breaks every reference to the old name |
| `add constraint ... check ... not valid` | Metadata only: new rows are checked, old rows stay unchecked until validated |
| `add constraint ... foreign key ... not valid` | `share row exclusive` on both tables: blocks writes, not reads; no scan |
| `validate constraint` | `share update exclusive`: scans every row, so it can run long, but reads and writes continue |
| `create index concurrently`, `drop index concurrently` | No transaction block allowed; slow, and a failure leaves an invalid index |

**Slow: rewrites or full scans under a blocking lock**

| Operation | Lock | Why it is slow |
| :--- | :--- | :--- |
| `add column ... default <volatile>` (`gen_random_uuid()`, `clock_timestamp()`, `random()`) | `access exclusive` | Rewrites every row |
| `alter column type` (most casts) | `access exclusive` | Rewrites the table to convert data |
| `set not null` without a matching check (or before PostgreSQL 12) | `access exclusive` | Full scan for NULLs |
| `add constraint` (validated check, unique, primary key) | `access exclusive` | Scans all rows or builds an index; blocks reads and writes |
| `add constraint ... foreign key` (validated) | `share row exclusive` | Scans all rows; blocks writes |
| `create index` without `concurrently` | `share` | Blocks writes for the whole build |
| `cluster`, `vacuum full` | `access exclusive` | Rewrites the table |

Casts that stay metadata-only: widening `varchar(n)`, `varchar` to `text`, and
raising the precision of `numeric` at the same scale. `timestamp` to
`timestamptz` skips the rewrite only while the session time zone is `UTC`;
otherwise it rewrites. `integer` to `bigint` always rewrites.

`now()` is a stable function, not a volatile one: `add column ... default now()`
does not rewrite the table, but every existing row receives the migration's
timestamp. When rows need their own times, add the column without a default and
backfill.

## The lock queue

A fast statement can still stall: it waits behind one long-running query, and
while it waits, every query that arrives afterwards queues behind it.

```sql
set lock_timeout = '5s';        -- give up instead of queueing behind a long query
set statement_timeout = '30s';  -- safety net for a slower-than-expected statement
alter table orders add column tracking_number text;
reset lock_timeout;
reset statement_timeout;
```

- `lock_timeout`: seconds for most applications, tens to hundreds of
  milliseconds with a retry loop for high-traffic systems. On a lock timeout,
  look at `pg_stat_activity` for the blocker, wait, then retry.
- `statement_timeout`: a generous multiple of the expected duration. Leave it
  off for a long `create index concurrently`, which would have to restart if
  killed near the end.

## Safe patterns

- **Add a column with a volatile default**: add it nullable, backfill in
  batches, then set the default and `not null`.
- **Set not null (PostgreSQL 12 to 17)**: add `check (col is not null)` as
  `not valid`, `validate constraint`, then `set not null` uses the check and
  skips the scan; drop the redundant check. PostgreSQL 18 stores `not null` as
  a constraint instead: `alter table t add constraint col_nn not null col not
  valid;` followed by `alter table t validate constraint col_nn;`.
- **Add a foreign key**: `add constraint ... not valid`, then
  `validate constraint`.
- **Add an index**: `create index concurrently`. After a failure it leaves an
  invalid index (D07); drop it concurrently and retry.
- **Add a unique constraint**: build the unique index concurrently, then
  `add constraint ... unique using index <name>`.
- **Change a type on a large table**: add a new column, backfill in batches,
  swap the names. Check first that no cast fails on real values.
- **Drop or rename a column on a live system**: deploy code that no longer
  uses the old name first; drop in a later migration. `drop column` does not
  erase the data on disk; sensitive data needs `vacuum full` or a dump and
  restore to disappear.
- **Backfill in batches**: never one `update` over the whole table.

  ```sql
  -- run until it affects 0 rows
  with batch as (
    select id from orders where amount_new is null
    order by id limit 10000 for update skip locked
  )
  update orders set amount_new = amount
  where id in (select id from batch);
  ```

  Sleep 50 to 200 ms between batches, commit each batch, and run `vacuum` (not
  `vacuum full`) afterwards. If a single transaction must hold several
  statements, remember that all their locks last until `commit`.

## Rehearse on a copy

Empty test databases hide every migration problem. Restore a dump into a
scratch database, run the migration there, and time it. Do this on a staging
server or a local container, not on the production instance:

```sh
docker compose exec -T <db-service> sh -c 'createdb -U "$POSTGRES_USER" migration_test && pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB" | psql -X -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d migration_test'
```

Pre-migration checks against real data:

- **Before `not null`**: `select count(*) from t where col is null;`
- **Before a unique constraint**: group by the key with `having count(*) > 1`.
- **Before a foreign key**: left join the parent and count rows with no match.
- **Before a type change**: test the cast on every value (`where not
  (col::text ~ '<pattern>')`), or run it inside a transaction and roll back.
- **Before a backfill**: time one batch and extrapolate.

## Rollback

| Reversible | Irreversible |
| :--- | :--- |
| `add column`, `add constraint`, `create index` (drop them again) | `drop column`, `drop table` (the data is gone once vacuum has run) |
| `rename column x to y` (rename back, if nothing else moved) | `alter column type` with a lossy cast |
| `set default` (restore the old default) | `delete`, `truncate` in a data cleanup |

Write the rollback down before running anything in the right column; those
need a backup or a restored copy.

## Migration-tool notes

- **One transaction or several?** A tool that wraps several migrations in one
  transaction holds every lock until the final commit. Put slow or risky DDL in
  its own migration.
- **Alembic**: runs the whole `upgrade` in one transaction by default.
  `create index concurrently` must use `postgresql_concurrently=True` inside
  `with op.get_context().autocommit_block():`. A volatile
  `server_default=sa.text("gen_random_uuid()")` on `add_column` rewrites the
  table. For risky DDL, `op.execute("set local lock_timeout = '5s'")` at the
  top of the migration; inside `autocommit_block()` there is no transaction,
  so use `set lock_timeout` and `reset lock_timeout` around the statement.
- **Flyway**: each script is its own transaction unless a `<file>.sql.conf`
  sidecar sets `executeInTransaction=false`, which concurrent index builds
  need.
- Whatever the tool: never edit an applied migration, keep the chain linear,
  and update the ORM models and the schema document in the same change.

## After the migration

- `analyze` tables that received large data changes so the planner sees the new
  distribution.
- Confirm the result: the column or constraint exists (`pg_constraint`,
  `information_schema.columns`), the new index is valid (D07), the backfill left
  no rows behind, and the target query's plan uses the new index.
- Check `pg_stat_user_tables` (D03) for dead tuples and the last vacuum.
