-- postgres-review diagnostics: read-only checks D01 to D20.
--
-- Usage:
--   psql -X -q -v ON_ERROR_STOP=1 -P pager=off -d <db> -f diagnostics.sql
--   psql ... -f diagnostics.sql -v include_stats=1      # adds D14 (reads pg_stats)
--
-- Output: one result set per check behind an "== Dnn name ==" header. Every
-- row carries a `check` column, so `grep D05` isolates one result set.
-- The script opens a read-only transaction, reads catalogs and planner
-- statistics only, and never reads row values. D14 is opt-in because pg_stats
-- keeps sampled values. Requires PostgreSQL 13 or newer.
--
-- Catalog facts the checks rely on:
--   * pg_index.indkey lists indnatts entries: the first indnkeyatts are the
--     searchable key columns, the rest are INCLUDE columns. Expression
--     columns appear as 0. Casting int2vector and oidvector to arrays yields
--     0-based arrays; slices normalize them before array equality.
--   * relkind has no 'u': unlogged tables are 'r' with relpersistence 'u'.
--   * Partitioned parents have no storage: size functions return 0 for them.

\set ON_ERROR_STOP on
\pset pager off

begin read only;
set local statement_timeout = '60s';
set local lock_timeout = '5s';

\echo == D01 server and session ==
select 'D01' as check,
       current_database() as database,
       current_user as role,
       current_setting('server_version_num')::int / 10000 as major,
       pg_postmaster_start_time() as server_started,
       (select stats_reset from pg_stat_database where datname = current_database()) as stats_reset,
       current_setting('shared_buffers') as shared_buffers,
       current_setting('work_mem') as work_mem,
       current_setting('max_connections') as max_connections,
       current_setting('random_page_cost') as random_page_cost,
       current_setting('effective_cache_size') as effective_cache_size,
       current_setting('autovacuum') as autovacuum;

\echo == D02 extensions ==
select 'D02' as check, extname as extension, extversion as version
from pg_extension
order by extname;

\echo == D03 table inventory, sizes, and maintenance ==
-- est_rows -1 means the table has never been analyzed, so the planner has no
-- statistics for it. Harmless for tiny tables. A partitioned parent
-- (note = partitioned) has no storage of its own: its table_size and
-- index_size sum the leaf partitions, while reltuples and the scan counters
-- stay on the partitions.
with sizes as (
  select c.oid,
         case when c.relkind = 'p' then leaf.table_bytes else pg_table_size(c.oid) end as table_bytes,
         case when c.relkind = 'p' then leaf.index_bytes else pg_indexes_size(c.oid) end as index_bytes,
         case when c.relkind = 'p' then leaf.total_bytes else pg_total_relation_size(c.oid) end as total_bytes
  from pg_class c
  left join lateral (
    select coalesce(sum(pg_table_size(pt.relid)), 0) as table_bytes,
           coalesce(sum(pg_indexes_size(pt.relid)), 0) as index_bytes,
           coalesce(sum(pg_total_relation_size(pt.relid)), 0) as total_bytes
    from pg_partition_tree(c.oid) pt
    where pt.isleaf
  ) leaf on c.relkind = 'p'
  where c.relkind in ('r', 'p')
)
select 'D03' as check,
       n.nspname as schema,
       c.relname as table,
       case when c.relkind = 'p' then 'partitioned' end as note,
       c.reltuples::bigint as est_rows,
       pg_size_pretty(z.table_bytes) as table_size,
       pg_size_pretty(z.index_bytes) as index_size,
       (select count(*) from pg_inherits i where i.inhparent = c.oid) as partitions,
       s.seq_scan,
       s.idx_scan,
       s.n_live_tup,
       s.n_dead_tup,
       round(s.n_dead_tup::numeric / nullif(s.n_live_tup + s.n_dead_tup, 0), 3) as dead_ratio,
       s.last_vacuum,
       s.last_autovacuum,
       s.last_analyze,
       s.last_autoanalyze
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
left join pg_stat_user_tables s on s.relid = c.oid
join sizes z on z.oid = c.oid
where c.relkind in ('r', 'p')
  and c.relpersistence <> 't'
  and not c.relispartition
  and n.nspname not in ('pg_catalog', 'information_schema')
  and n.nspname not like 'pg_toast%'
order by z.total_bytes desc, n.nspname, c.relname;

\echo == D04 tables without a primary key ==
select 'D04' as check,
       n.nspname as schema,
       c.relname as table,
       c.reltuples::bigint as est_rows
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where c.relkind in ('r', 'p')
  and c.relpersistence <> 't'
  and n.nspname not in ('pg_catalog', 'information_schema')
  and n.nspname not like 'pg_toast%'
  and not exists (select 1 from pg_constraint k where k.conrelid = c.oid and k.contype = 'p')
order by n.nspname, c.relname;

\echo == D05 foreign key columns without a usable index ==
-- A foreign key is covered when a valid, non-partial B-tree or hash index
-- starts with exactly the foreign key columns among its key columns. INCLUDE
-- columns are not searchable and do not count; expression columns after the
-- foreign key columns do not hurt.
select 'D05' as check,
       n.nspname as schema,
       c.relname as table,
       k.conname as constraint,
       pg_get_constraintdef(k.oid) as fk_definition
from pg_constraint k
join pg_class c on c.oid = k.conrelid
join pg_namespace n on n.oid = c.relnamespace
where k.contype = 'f'
  and n.nspname not in ('pg_catalog', 'information_schema')
  and not exists (
    select 1
    from pg_index i
    join pg_class ic on ic.oid = i.indexrelid
    join pg_am am on am.oid = ic.relam
    where i.indrelid = k.conrelid
      and i.indisvalid
      and i.indpred is null
      and am.amname in ('btree', 'hash')
      and i.indnkeyatts >= cardinality(k.conkey)
      and (i.indkey::smallint[])[0:cardinality(k.conkey) - 1] @> k.conkey::smallint[]
  )
order by c.relname, k.conname;

\echo == D06 constraints not validated ==
select 'D06' as check,
       n.nspname as schema,
       c.relname as table,
       k.conname as constraint,
       case k.contype when 'p' then 'primary key' when 'u' then 'unique'
            when 'f' then 'foreign key' when 'c' then 'check'
            when 'x' then 'exclusion' when 'n' then 'not null'
            else k.contype::text end as kind,
       pg_get_constraintdef(k.oid) as definition
from pg_constraint k
join pg_class c on c.oid = k.conrelid
join pg_namespace n on n.oid = c.relnamespace
where not k.convalidated
  and n.nspname not in ('pg_catalog', 'information_schema')
order by c.relname, k.conname;

\echo == D07 indexes not valid or not ready ==
select 'D07' as check,
       n.nspname as schema,
       t.relname as table,
       i.relname as index,
       pg_get_indexdef(i.oid) as definition,
       x.indisvalid as valid,
       x.indisready as ready,
       pg_size_pretty(pg_relation_size(i.oid)) as size
from pg_index x
join pg_class i on i.oid = x.indexrelid
join pg_class t on t.oid = x.indrelid
join pg_namespace n on n.oid = t.relnamespace
where (not x.indisvalid or not x.indisready)
  and n.nspname not in ('pg_catalog', 'information_schema')
  and n.nspname not like 'pg_toast%'
order by t.relname, i.relname;

\echo == D08 indexes with zero scans since statistics reset ==
-- Every unique index is excluded (primary key, unique constraint, and
-- standalone or partial unique indexes): uniqueness needs them regardless of
-- scans, as do exclusion constraints. Partitioned parent indexes are excluded
-- because their scans are counted on the partitions.
select 'D08' as check,
       n.nspname as schema,
       t.relname as table,
       i.relname as index,
       pg_get_indexdef(i.oid) as definition,
       pg_size_pretty(pg_relation_size(i.oid)) as size,
       s.idx_scan,
       (select stats_reset from pg_stat_database where datname = current_database()) as stats_reset
from pg_stat_user_indexes s
join pg_class i on i.oid = s.indexrelid
join pg_index x on x.indexrelid = i.oid
join pg_class t on t.oid = s.relid
join pg_namespace n on n.oid = t.relnamespace
where s.idx_scan = 0
  and i.relkind <> 'I'
  and not x.indisunique
  and not exists (select 1 from pg_constraint k where k.conindid = i.oid and k.contype = 'x')
order by pg_relation_size(i.oid) desc, t.relname, i.relname;

\echo == D09 duplicate or prefix-redundant indexes ==
-- covered_index is made redundant by covering_index, which searches with at
-- least the key columns of covered_index, with the same operator classes,
-- options, and collations, and stores at least its INCLUDE columns. Plain-column
-- indexes only. A unique index is only reported against a unique index on the
-- same key columns. Equal-width unique indexes can still differ in
-- NULLS NOT DISTINCT (PostgreSQL 15+); read the definitions before dropping
-- anything.
with ix as (
  select x.indexrelid, x.indrelid, x.indisvalid, x.indisunique, x.indpred, x.indexprs, x.indnkeyatts,
         (x.indkey::smallint[])[0:x.indnkeyatts - 1] as keys,
         (x.indkey::smallint[])[0:cardinality(x.indkey::smallint[]) - 1] as all_keys,
         (x.indclass::oid[])[0:cardinality(x.indclass::oid[]) - 1] as classes,
         (x.indoption::smallint[])[0:cardinality(x.indoption::smallint[]) - 1] as options,
         (x.indcollation::oid[])[0:cardinality(x.indcollation::oid[]) - 1] as collations
  from pg_index x
  join pg_class t on t.oid = x.indrelid
  join pg_namespace n on n.oid = t.relnamespace
  where n.nspname not in ('pg_catalog', 'information_schema')
    and n.nspname not like 'pg_toast%'
)
select 'D09' as check,
       n.nspname as schema,
       t.relname as table,
       a.relname as covered_index,
       exists (select 1 from pg_constraint k where k.conindid = a.oid) as covered_backs_constraint,
       pg_get_indexdef(a.oid) as covered_definition,
       b.relname as covering_index,
       exists (select 1 from pg_constraint k where k.conindid = b.oid) as covering_backs_constraint,
       pg_get_indexdef(b.oid) as covering_definition
from ix p
join ix q on q.indrelid = p.indrelid and q.indexrelid <> p.indexrelid
join pg_class a on a.oid = p.indexrelid
join pg_class b on b.oid = q.indexrelid
join pg_class t on t.oid = p.indrelid
join pg_namespace n on n.oid = t.relnamespace
where p.indisvalid
  and q.indisvalid
  and p.indpred is null
  and q.indpred is null
  -- expression columns are encoded as 0 in indkey, so two different expression
  -- indexes would look identical; plain-column indexes only
  and p.indexprs is null
  and q.indexprs is null
  and a.relam = b.relam
  and p.indnkeyatts <= q.indnkeyatts
  and q.keys[1:p.indnkeyatts] = p.keys
  and q.classes[1:p.indnkeyatts] = p.classes
  and q.options[1:p.indnkeyatts] = p.options
  and q.collations[1:p.indnkeyatts] = p.collations
  -- INCLUDE columns count as stored whatever their position
  and q.all_keys @> p.all_keys
  and (not p.indisunique or (q.indisunique and p.indnkeyatts = q.indnkeyatts))
  and (p.indnkeyatts < q.indnkeyatts
       or cardinality(p.all_keys) < cardinality(q.all_keys)
       or (not p.indisunique and q.indisunique)
       or (p.indnkeyatts = q.indnkeyatts
           and cardinality(p.all_keys) = cardinality(q.all_keys)
           and a.oid < b.oid))
order by t.relname, a.relname, b.relname;

\echo == D10 index inventory and usage ==
select 'D10' as check,
       n.nspname as schema,
       t.relname as table,
       i.relname as index,
       pg_get_indexdef(i.oid) as definition,
       x.indisprimary as "primary",
       x.indisunique as "unique",
       s.idx_scan,
       pg_size_pretty(pg_relation_size(i.oid)) as size
from pg_index x
join pg_class i on i.oid = x.indexrelid
join pg_class t on t.oid = x.indrelid
join pg_namespace n on n.oid = t.relnamespace
left join pg_stat_user_indexes s on s.indexrelid = i.oid
where n.nspname not in ('pg_catalog', 'information_schema')
  and n.nspname not like 'pg_toast%'
order by t.relname, i.relname;

\echo == D11 column inventory ==
select 'D11' as check,
       n.nspname as schema,
       c.relname as table,
       a.attnum as pos,
       a.attname as column,
       format_type(a.atttypid, a.atttypmod) as data_type,
       a.attnotnull as not_null,
       pg_get_expr(d.adbin, d.adrelid) as "default",
       case a.attidentity when 'a' then 'always' when 'd' then 'by default' end as identity,
       case a.attgenerated when 's' then 'stored' when 'v' then 'virtual' end as generated,
       col_description(a.attrelid, a.attnum) as comment
from pg_attribute a
join pg_class c on c.oid = a.attrelid
join pg_namespace n on n.oid = c.relnamespace
left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
where c.relkind in ('r', 'p')
  and c.relpersistence <> 't'
  and a.attnum > 0
  and not a.attisdropped
  and n.nspname not in ('pg_catalog', 'information_schema')
order by c.relname, a.attnum;

\echo == D12 constraint inventory ==
select 'D12' as check,
       n.nspname as schema,
       c.relname as table,
       k.conname as constraint,
       case k.contype when 'p' then 'primary key' when 'u' then 'unique'
            when 'f' then 'foreign key' when 'c' then 'check'
            when 'x' then 'exclusion' when 'n' then 'not null'
            else k.contype::text end as kind,
       k.convalidated as validated,
       pg_get_constraintdef(k.oid) as definition
from pg_constraint k
join pg_class c on c.oid = k.conrelid
join pg_namespace n on n.oid = c.relnamespace
where n.nspname not in ('pg_catalog', 'information_schema')
order by c.relname, k.contype, k.conname;

\echo == D13 column types and defaults that usually need attention ==
select 'D13' as check,
       n.nspname as schema,
       c.relname as table,
       a.attname as column,
       format_type(a.atttypid, a.atttypmod) as data_type,
       case
         when a.atttypid = 'timestamp'::regtype then 'timestamp without time zone: prefer timestamptz'
         when a.atttypid = 'timetz'::regtype then 'time with time zone (timetz): discouraged, prefer timestamptz'
         when a.atttypid = 'money'::regtype then 'money: prefer numeric(p,s)'
         when a.atttypid = 'bpchar'::regtype then 'char(n) pads values: prefer text'
         when a.atttypid = 'varchar'::regtype and a.atttypmod > 4 then 'varchar(n): keep the limit only if it is a business rule'
         when a.atttypid = 'json'::regtype then 'json: prefer jsonb'
         when a.attidentity = '' and pg_get_expr(d.adbin, d.adrelid) ~ '^nextval\(' then 'serial-style default: prefer generated ... as identity'
         when a.atttypid = 'uuid'::regtype and pg_get_expr(d.adbin, d.adrelid) ~ '^gen_random_uuid\(\)$' then 'random uuid default: consider time-ordered uuidv7 on high-volume tables'
         else 'review'
       end as note
from pg_attribute a
join pg_class c on c.oid = a.attrelid
join pg_namespace n on n.oid = c.relnamespace
left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
where c.relkind in ('r', 'p')
  and c.relpersistence <> 't'
  and a.attnum > 0
  and not a.attisdropped
  and n.nspname not in ('pg_catalog', 'information_schema')
  and (
       a.atttypid in ('timestamp'::regtype, 'timetz'::regtype, 'money'::regtype, 'bpchar'::regtype, 'json'::regtype)
    or (a.atttypid = 'varchar'::regtype and a.atttypmod > 4)
    or (a.attidentity = '' and pg_get_expr(d.adbin, d.adrelid) ~ '^nextval\(')
    or (a.atttypid = 'uuid'::regtype and pg_get_expr(d.adbin, d.adrelid) ~ '^gen_random_uuid\(\)$')
  )
order by c.relname, a.attname;

\if :{?include_stats}
\if :include_stats
\echo == D14 low-cardinality text columns without a check constraint ==
-- Opt-in: pg_stats holds sampled values from the data. Free-text and
-- provider-controlled columns show up too; judge whether the value set is
-- really closed before proposing a check constraint.
select 'D14' as check,
       s.schemaname as schema,
       s.tablename as table,
       s.attname as column,
       s.n_distinct as distinct_values,
       s.most_common_vals::text as common_values
from pg_stats s
join pg_class c on c.relname = s.tablename
join pg_namespace n on n.oid = c.relnamespace and n.nspname = s.schemaname
join pg_attribute a on a.attrelid = c.oid and a.attname = s.attname
where s.n_distinct between 1 and 20
  and a.atttypid = 'text'::regtype
  and c.relkind in ('r', 'p', 'm', 'v')
  and c.relpersistence <> 't'
  and s.schemaname not in ('pg_catalog', 'information_schema')
  and s.schemaname not like 'pg_toast%'
  and not exists (
    select 1
    from pg_constraint k
    where k.conrelid = c.oid
      and k.contype = 'c'
      and k.conkey @> array[a.attnum]
  )
order by s.tablename, s.attname;
\else
\echo == D14 skipped: pass -v include_stats=1 to include pg_stats-based checks ==
\endif
\else
\echo == D14 skipped: pass -v include_stats=1 to include pg_stats-based checks ==
\endif

\echo == D15 identifiers that are not lowercase snake_case ==
select 'D15' as check, x.object_kind, x.schema, x.name
from (
  select 'table' as object_kind, n.nspname as schema, c.relname as name
  from pg_class c
  join pg_namespace n on n.oid = c.relnamespace
  where c.relkind in ('r', 'p', 'v', 'm')
    and c.relpersistence <> 't'
    and n.nspname not in ('pg_catalog', 'information_schema')
    and n.nspname not like 'pg_toast%'
    and c.relname !~ '^[a-z][a-z0-9_]*$'
  union all
  select 'column', n.nspname, c.relname || '.' || a.attname
  from pg_attribute a
  join pg_class c on c.oid = a.attrelid
  join pg_namespace n on n.oid = c.relnamespace
  where c.relkind in ('r', 'p', 'v', 'm')
    and c.relpersistence <> 't'
    and a.attnum > 0
    and not a.attisdropped
    and n.nspname not in ('pg_catalog', 'information_schema')
    and n.nspname not like 'pg_toast%'
    and a.attname !~ '^[a-z][a-z0-9_]*$'
  union all
  select 'index', n.nspname, i.relname
  from pg_class i
  join pg_namespace n on n.oid = i.relnamespace
  where i.relkind in ('i', 'I')
    and n.nspname not in ('pg_catalog', 'information_schema')
    and n.nspname not like 'pg_toast%'
    and i.relname !~ '^[a-z][a-z0-9_]*$'
) x
order by x.object_kind, x.schema, x.name;

\echo == D16 sequences not owned by a column ==
-- Serial and identity sequences are owned by their column ('a' or 'i' in
-- pg_depend.deptype, pointing at the column). A standalone sequence needs a
-- documented purpose.
select 'D16' as check,
       n.nspname as schema,
       s.relname as sequence
from pg_class s
join pg_namespace n on n.oid = s.relnamespace
where s.relkind = 'S'
  and n.nspname not in ('pg_catalog', 'information_schema')
  and not exists (
    select 1 from pg_depend d
    where d.classid = 'pg_class'::regclass
      and d.objid = s.oid
      and d.refclassid = 'pg_class'::regclass
      and d.refobjsubid > 0
      and d.deptype in ('a', 'i')
  )
order by n.nspname, s.relname;

\echo == D17 user triggers ==
select 'D17' as check,
       n.nspname as schema,
       c.relname as table,
       t.tgname as trigger,
       case t.tgenabled when 'O' then 'enabled' when 'D' then 'disabled'
            when 'R' then 'replica only' when 'A' then 'always' else t.tgenabled::text end as state,
       pg_get_triggerdef(t.oid) as definition
from pg_trigger t
join pg_class c on c.oid = t.tgrelid
join pg_namespace n on n.oid = c.relnamespace
where not t.tgisinternal
  and n.nspname not in ('pg_catalog', 'information_schema')
order by c.relname, t.tgname;

\echo == D18 user functions and procedures without a fixed search_path ==
-- Matters most for security definer functions: an attacker-controlled
-- search_path can redirect unqualified references. Functions owned by an
-- extension and aggregates are left out.
select 'D18' as check,
       n.nspname as schema,
       p.proname as function,
       pg_get_function_identity_arguments(p.oid) as arguments,
       p.prosecdef as security_definer,
       coalesce(array_to_string(p.proconfig, ', '), '') as settings
from pg_proc p
join pg_namespace n on n.oid = p.pronamespace
where n.nspname not in ('pg_catalog', 'information_schema')
  and p.prokind in ('f', 'p')
  and not exists (
    select 1 from unnest(p.proconfig) as cfg
    where cfg like 'search_path=%'
  )
  and not exists (
    select 1 from pg_depend d
    where d.classid = 'pg_proc'::regclass
      and d.objid = p.oid
      and d.deptype = 'e'
  )
order by p.prosecdef desc, n.nspname, p.proname;

\echo == D19 tables with the most sequential-scan work ==
-- avg_rows_per_seq_scan close to n_live_tup means every sequential scan reads
-- the whole table; many such scans on a large table are index candidates.
-- Small tables scan by design. Compare with the query list before adding.
select 'D19' as check,
       s.schemaname as schema,
       s.relname as table,
       s.seq_scan,
       s.seq_tup_read,
       s.idx_scan,
       s.n_live_tup,
       case when s.seq_scan > 0
            then round(s.seq_tup_read::numeric / s.seq_scan, 1) end as avg_rows_per_seq_scan
from pg_stat_user_tables s
where s.seq_scan > 0
order by s.seq_tup_read desc
limit 20;

-- D20 runs only when pg_stat_statements is installed, preloaded, readable by
-- the current role, and recent enough to have total_exec_time (version 1.8+).
-- shared_preload_libraries is readable only by roles with pg_read_all_settings;
-- other roles are assumed to have the library loaded, and the query itself is
-- allowed to fail without aborting the script.
select coalesce(max(n.nspname), '') as pgss_schema,
       coalesce(bool_or(
         has_schema_privilege(e.extnamespace, 'USAGE')
         and (case when v.oid is not null then has_table_privilege(v.oid, 'SELECT') else false end)
         and (case when pg_has_role('pg_read_all_settings', 'member')
                   then current_setting('shared_preload_libraries') ~ '\mpg_stat_statements\M'
                   else true end)
         and exists (select 1 from pg_attribute att
                     where att.attrelid = v.oid and attname = 'total_exec_time')), false) as pgss_ready
from pg_extension e
join pg_namespace n on n.oid = e.extnamespace
left join pg_class v on v.relname = 'pg_stat_statements' and v.relnamespace = e.extnamespace
where e.extname = 'pg_stat_statements' \gset
\if :pgss_ready
\echo == D20 top queries by total time (pg_stat_statements) ==
\set ON_ERROR_STOP off
select 'D20' as check,
       q.calls,
       round(q.total_exec_time::numeric, 1) as total_ms,
       round(q.mean_exec_time::numeric, 2) as mean_ms,
       round(q.rows::numeric / nullif(q.calls, 0), 1) as rows_per_call,
       left(regexp_replace(q.query, '\s+', ' ', 'g'), 200) as query
from :"pgss_schema".pg_stat_statements q
where q.dbid = (select oid from pg_database where datname = current_database())
  and q.query !~ '\$\d+ as check|server_started'   -- leave out this script's own queries
order by q.total_exec_time desc
limit 20;
\set ON_ERROR_STOP on
\else
\echo == D20 skipped: pg_stat_statements is not installed and loaded in this database ==
\endif

rollback;
