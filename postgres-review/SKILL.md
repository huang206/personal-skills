---
name: postgres-review
description: >-
  Review a PostgreSQL database design against best practices, find problems and
  optimizations, explore a database safely, and write psql scripts for it. Use
  when asked to audit or sanity-check a schema (tables, keys, constraints, data
  types, indexes, naming), to explain why a query or database is slow, bloated,
  or misbehaving and how to fix it, to inspect an unfamiliar PostgreSQL database
  or run SQL against it read-only, or to judge whether a schema change
  (ALTER TABLE, new migration) is safe on a live table. PostgreSQL only; not for
  MySQL, SQLite, SQL Server, or ORM-specific usage.
license: MIT
metadata:
  author: safulas
  adapted-from:
    - timescale/pg-aiguide@1aef6e452b97fae580d57677a807fd0d601ddc7b (Apache-2.0)
    - supabase/agent-skills@c9be0e931b7930f7d02126d04774d904c381e7d7 (MIT)
---

# PostgreSQL review

Review a PostgreSQL database (13 or newer, any hosting) against best practices,
propose fixes with evidence, and verify them. Also covers safe read-only access
to a database and the SQL-script habits that go with it. Version-specific rules
name the version they need.

## Inputs

- A way to run `psql` against the database, documented by the project or supplied by the user.
- The DDL: the live database, a `pg_dump --schema-only` file, or migration files.
- The query side: ORM models, repository code, raw SQL, list endpoints. Indexes follow queries, so a structure-only review cannot judge whether indexes fit.

Without a live connection, review from DDL and code only, and list the runtime checks that were skipped.

## Platform terminology

This skill is agent-neutral:

- **Parent** is the agent that runs the review and owns the report.
- **Review session** is a `psql` session opened read-only for evidence collection.
- **Change session** is a separate `psql` session used only for approved changes.

### Harness mapping (`opencode` / `agy`)

- **`opencode`**: `read` for file inspection; `shell` for every `psql` call; `task` is optional because the parent runs the workflow itself.
- **`agy` (Antigravity)**: `read_file` for file inspection; `invoke_subagent` for optional delegation. Read-only sub-agent sandboxes cannot run `psql` in containers without user namespaces, so the parent runs every command.
- **Temp directory**: `/tmp/opencode/` in `opencode`, `/tmp/agy/` in `agy`, otherwise `$TMPDIR`. Create `<tmp>/postgres-review/` and keep every script and output file there, never inside the repository.
- Pass absolute paths whenever a path crosses a tool boundary.

## Workflow

### 0. Read the project's own rules first

Check `AGENTS.md`, `README`, the data-model document, and the migration tool configuration. A documented decision ("no foreign keys by design", "status columns are text, not enum types") is a constraint, not a defect: do not report it as a finding. At most, list it under *Trade-offs accepted* with what the decision costs.

### 1. Find the connection path

- Look in the project docs, compose files, `.env.example` (variable names only), and ORM configuration.
- Prefer commands that keep credentials inside the environment:

  ```sh
  docker compose exec -T <db-service> sh -c 'exec psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'   # Docker Compose
  psql "$DATABASE_URL"                                                                          # exported variable
  ```

- Never echo, paste, or copy credential values. Reference them by variable name.
- If nothing is documented, ask for the command. Do not guess ports or user names.
- Confirm identity once: `select current_database(), current_user, version();`

### 2. Open a read-only review session

- Flags: `psql -X -q -v ON_ERROR_STOP=1 -P pager=off`. `-X` skips `psqlrc`, `ON_ERROR_STOP` stops a script at its first error.
- Session settings:

  ```sql
  set default_transaction_read_only = on;
  set statement_timeout = '30s';
  set lock_timeout = '5s';
  ```

- Write SQL to a file under the temp directory and run it with `-f <absolute path>`. To feed a file through Docker without a bind mount, use `-f -` and redirect stdin.
- Check size before any scan: `reltuples` in `pg_class` is an estimate that costs nothing. Never run an unbounded `select *` or `count(*)` to orient yourself. Pre-flight expensive reads with plain `explain` (no `analyze`).

### 3. Collect evidence

1. **DDL snapshot**: `pg_dump --schema-only --no-owner --no-privileges` into the temp directory.
2. **Diagnostics**: run `<skill-dir>/references/diagnostics.sql`:

   ```sh
   psql -X -q -v ON_ERROR_STOP=1 -P pager=off -d <db> -f <skill-dir>/references/diagnostics.sql > <tmp>/postgres-review/diagnostics.txt
   ```

   Each check prints an `== Dnn name ==` header and carries a `check` column, so `grep D05` finds one result set. The script reads catalogs and planner statistics only and opens its own read-only transaction. D14 (sampled values from `pg_stats`) needs `-v include_stats=1`; D20 needs `pg_stat_statements`.
3. **Query patterns**: for each table, list the filters, joins, sorts, and upserts the application issues.
4. **Optional**: the D20 top-query list.

### 4. Review against the design checklist

Load [design-checklist.md](references/design-checklist.md). Go table by table in DDL order: primary key, uniqueness, foreign keys and their indexes, nullability and defaults, data types, status columns, JSON and arrays, naming, then indexes against the query patterns. Record each item as pass, fail, or not applicable, with the evidence (DDL line, catalog row, or stats row) next to it.

### 5. Interpret runtime statistics

- `idx_scan = 0` means "unused since statistics were reset", not "unused". Compare with `stats_reset` and `pg_postmaster_start_time()` from D01.
- A sequential scan on a small table (a few hundred pages or fewer) is the planner being correct. Do not propose indexes there.
- Dead tuples right after a bulk load are normal. Re-check after autovacuum has run before calling it bloat.
- A constraint-backed or unique index (primary key, unique constraint,
  standalone or partial unique index, exclusion) is needed for enforcement
  even when it has zero scans. D08 already excludes those.

### 6. Report

Lead with a 3-line executive summary so readers see the highest risk and
recommended action before detailed P1-P3 findings:

```text
## Executive Summary
- Highest risk: <most urgent P1 finding, or "no P1 defects found">
- Impact: <affected tables/queries and business/operational risk>
- Next action: <top recommended fix or approval required>

## Findings
### [P1] Short title
- Where: schema.table or query
- Evidence: the DDL line, catalog row, or plan that shows the problem
- Why it matters: the impact, with a number when one exists
- Fix: SQL or a migration sketch
- Risk of fix: lock class from migration-safety.md
- Verify: the query or explain check that proves the fix

## Verified OK
## Trade-offs accepted (documented decisions)
## Not assessed (what was skipped and why)
```

- **P1**: correctness or data-integrity risk, or an outage-level lock on a live table. **P2**: performance or maintainability cost with measurable impact. **P3**: hygiene.
- Every finding cites something observed. Label inference as inference.
- *Verified OK* is part of the report: it shows what the review covered.

### 7. Optimize and verify

- Baseline the real query with realistic parameters: `explain (analyze, buffers)`. `analyze` executes the statement, so run it on `select` statements only in the review session.
- Apply the change (with approval, see Guardrails), re-run the same `explain`, and compare execution time and buffer counts.
- Before dropping an index: zero scans across a window that covers a full business cycle (month-end jobs included), and no constraint depends on it.

### 8. Change the schema through the project's migration tool

- Classify every DDL statement with [migration-safety.md](references/migration-safety.md) before writing the migration.
- Keep ORM models, the migration, and the schema document in sync. Never edit an applied migration.
- Run the pre-migration checks (nulls, duplicates, orphans, cast failures) on realistic data, rehearse on a copy, and define the rollback before anything irreversible.

## Writing SQL scripts

- One purpose per file. Start with a comment: purpose, read-only or writes, target database.
- Values: pass psql variables with `-v name=value` and interpolate with `:'name'` (quoted literal). Identifiers: `:"name"` (quoted identifier). Never build SQL from untrusted input by string concatenation.
- Explicit column lists, schema-qualified names, `order by` for deterministic output, `limit` for exploratory reads.
- Data changes: one transaction (`begin` ... `commit`) per file or per batch, check row counts, keep `ON_ERROR_STOP` on so a failure aborts the batch.
- [exploration.md](references/exploration.md) has the orientation queries and psql conventions for an unfamiliar database.

## Guardrails

- Read-only by default. DDL, DML, `vacuum full`, `cluster`, `reindex`, `explain analyze` on a write statement, and dropping indexes or constraints each need explicit approval in the current task.
- `pg_cancel_backend` and `pg_terminate_backend` need approval. So do creating extensions and changing roles or privileges.
- Never disable triggers or constraints to make a load pass.
- No credential values in output, files, or commits.
- Keep result sets bounded. Aggregate instead of dumping rows.
- Approved changes run in a change session: no read-only default, `lock_timeout` set, one logical change at a time.

## References

- [design-checklist.md](references/design-checklist.md): rules for keys, constraints, types, status columns, JSON, naming, indexes, partitioning, and access patterns, each with the diagnostic that detects it.
- [diagnostics.sql](references/diagnostics.sql): read-only catalog and statistics checks D01 to D20.
- [exploration.md](references/exploration.md): orientation and drill-down queries, psql conventions, query pre-flight.
- [migration-safety.md](references/migration-safety.md): DDL lock classes, safe change patterns, rehearsal, rollback, migration-tool notes.
