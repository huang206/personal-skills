# Exploring a PostgreSQL database

Use this when the job is to understand a database, find where something lives,
or write a query against it. For a design review, the workflow in `SKILL.md`
still applies; this file adds the orientation queries and psql conventions.

Adapted from the schema-exploration guide of `timescale/pg-aiguide`; this file
is licensed under the Apache License, Version 2.0 (`LICENSE.apache-2.0`, see
`NOTICE`).

## Method

1. **Start from the question.** Do not inventory the whole server when the user
   asked about one table.
2. **Establish scope**: database, server version, role, and the schemas in play.
   Do not assume the application lives in `public`; check `search_path` and the
   schema list.
3. **Drill down only into relevant tables**: columns, constraints, indexes, and
   the foreign keys in both directions.
4. **Corroborate meaning** with comments, keys, and definitions. A name is a
   clue, not proof: a `customer_id` column without a foreign key may point at
   something else. Ask when the semantics stay ambiguous.
5. **Stop when the question is answered.** Name schema-qualified objects,
   separate observations from inferences, and state limitations (permissions,
   stale statistics, unknown application logic).

## Orientation queries

All queries are read-only and touch catalogs only.

```sql
-- Scope
select current_database(), current_user,
       current_setting('server_version_num')::int / 10000 as major;
show search_path;
select nspname as schema from pg_namespace
where nspname not in ('pg_catalog', 'information_schema') and nspname not like 'pg_toast%'
order by 1;

-- Relations and estimated sizes (reltuples is a planner estimate, not a count)
select n.nspname as schema, c.relname as name,
       case c.relkind when 'r' then 'table' when 'p' then 'partitioned table'
            when 'v' then 'view' when 'm' then 'materialized view' end as kind,
       c.reltuples::bigint as est_rows,
       pg_size_pretty(pg_total_relation_size(c.oid)) as total_size
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p', 'v', 'm')
  and n.nspname not in ('pg_catalog', 'information_schema') and n.nspname not like 'pg_toast%'
order by 1, 2;

-- Definitions of views, routines, and triggers
select n.nspname as schema, c.relname as view, pg_get_viewdef(c.oid) as definition
from pg_class c join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('v', 'm') and n.nspname = :'schema_name';

select n.nspname as schema, p.proname as function, pg_get_functiondef(p.oid) as definition
from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where n.nspname = :'schema_name' and p.prokind = 'f';

select n.nspname as schema, c.relname as table, t.tgname as trigger,
       case t.tgenabled when 'O' then 'enabled' when 'D' then 'disabled' else t.tgenabled::text end as state,
       pg_get_triggerdef(t.oid) as definition
from pg_trigger t
join pg_class c on c.oid = t.tgrelid
join pg_namespace n on n.oid = c.relnamespace
where not t.tgisinternal and n.nspname = :'schema_name' and c.relname = :'table_name';
```

Pass the variables with `psql -v schema_name=app -v table_name=orders`.

## Table drill-down

```sql
-- Columns: type, nullability, default, identity, generated, comment
select a.attnum as pos, a.attname as column,
       format_type(a.atttypid, a.atttypmod) as data_type,
       a.attnotnull as not_null,
       pg_get_expr(d.adbin, d.adrelid) as "default",
       case a.attidentity when 'a' then 'always' when 'd' then 'by default' end as identity,
       case a.attgenerated when 's' then 'stored' when 'v' then 'virtual' end as generated,
       col_description(a.attrelid, a.attnum) as comment
from pg_attribute a
left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
join pg_class c on c.oid = a.attrelid
join pg_namespace n on n.oid = c.relnamespace
where n.nspname = :'schema_name' and c.relname = :'table_name'
  and a.attnum > 0 and not a.attisdropped
order by a.attnum;

-- Constraints: use definitions, not names, to read keys and checks
select con.conname as constraint,
       case con.contype when 'p' then 'primary key' when 'u' then 'unique'
            when 'f' then 'foreign key' when 'c' then 'check' when 'x' then 'exclusion'
            when 'n' then 'not null' else con.contype::text end as kind,
       con.convalidated as validated,
       pg_get_constraintdef(con.oid, true) as definition
from pg_constraint con
join pg_class c on c.oid = con.conrelid
join pg_namespace n on n.oid = c.relnamespace
where n.nspname = :'schema_name' and c.relname = :'table_name'
order by con.contype, con.conname;

-- Indexes
select i.relname as index, pg_get_indexdef(i.oid) as definition,
       x.indisunique as "unique", x.indisvalid as valid
from pg_index x
join pg_class i on i.oid = x.indexrelid
join pg_class t on t.oid = x.indrelid
join pg_namespace n on n.oid = t.relnamespace
where n.nspname = :'schema_name' and t.relname = :'table_name'
order by i.relname;

-- Foreign keys pointing at this table (the constraints query above lists only
-- the outgoing ones)
select n.nspname as from_schema, c.relname as from_table, con.conname as constraint,
       pg_get_constraintdef(con.oid, true) as definition
from pg_constraint con
join pg_class c on c.oid = con.conrelid
join pg_namespace n on n.oid = c.relnamespace
where con.contype = 'f'
  and con.confrelid = (select t.oid from pg_class t join pg_namespace tn on tn.oid = t.relnamespace
                       where tn.nspname = :'schema_name' and t.relname = :'table_name')
order by c.relname, con.conname;
```

The PostgreSQL 18 `n` (not null) constraint kind never matches on older
versions; the query still runs there.

## Sizing without scanning

- `reltuples` in `pg_class` is a free estimate of the row count;
  `pg_total_relation_size()` is an exact size that reads no table data.
- Never run `count(*)` or `select *` just to orient yourself. When an exact
  count is genuinely needed on a large table, say so first.
- Row values are data. Structure and statistics answer most orientation
  questions; sample rows only when semantics cannot be settled otherwise, with
  an explicit `limit` and a stated reason for the chosen columns.

## psql conventions

- Run non-interactively: `psql -X -q -v ON_ERROR_STOP=1 -P pager=off -f file.sql`.
  `-X` skips `psqlrc`; `ON_ERROR_STOP` aborts a script at the first error.
- Values: `-v name=value`, interpolated as `:'name'` (a quoted SQL literal).
  Identifiers: `:"name"` (a quoted identifier). Raw `:name` is unsafe.
  With psql 16 or newer, `\bind :a :b` then `\g` binds `$1`, `$2` server-side.
- Useful session settings: `\x auto` (wide rows), `\timing on` (statement
  time), `\pset format csv` for machine-readable output.
- Export data with `\copy`, the client-side form that needs no server file
  access: `\copy (select ...) to 'out.csv' with (format csv, header)`.
- `\gset` stores a result in variables and `\if` branches on them; the
  diagnostics script uses this to skip optional checks.
- `\watch` repeats a query until interrupted and `\gexec` runs each result row
  as SQL. Use both only with a stated reason.
- Through Docker Compose, keep credentials inside the container and pipe the
  file over stdin so no bind mount is needed:

  ```sh
  docker compose exec -T <db-service> sh -c 'exec psql -X -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f -' < query.sql
  docker compose exec -T <db-service> sh -c 'exec pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --schema-only --no-owner --no-privileges' > schema.sql
  ```

## Pre-flight a query

1. Establish the result's grain: one row per what? Read the columns and keys
   that decide it, including every column of a composite key.
2. Build around that grain: a `left join` keeps rows with no match only while
   its predicate stays in the `on` clause. When a join to a table with several
   matching rows would multiply the result, test membership with `exists` or
   `in (select ...)` instead.
3. Pre-flight the final statement with `explain (costs off)` inside a read-only
   transaction with a statement timeout. This parses, binds, and plans without
   executing. Do not use `explain analyze` for pre-flight; it runs the query.
4. A plan proves mechanical validity under the current role, not correct
   business meaning. State assumptions and unverified semantics with the SQL.
5. Planning is not always free of side effects: foreign tables, planner hooks,
   and user-defined functions may run at plan time. Inspect unfamiliar objects
   before planning against them, and report "validation unavailable" rather than
   bypassing a restriction.
