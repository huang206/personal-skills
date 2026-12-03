#!/usr/bin/env python3
"""Self-test for postgres-review/references/diagnostics.sql (standard library only).

Creates a scratch database from tests/fixtures/seed.sql, runs the diagnostics
script against it, and checks that the planted violations are reported.

Requirements: a psql client that can reach PostgreSQL 13 or newer, where the
connecting role may create databases. Connection settings come from the usual
libpq environment variables (PGHOST, PGPORT, PGUSER, PGPASSWORD). When psql is
not on PATH, set PSQL to a command prefix, for example:

    PSQL="docker exec -i mycontainer psql -U postgres" python3 tests/selftest.py

The scratch database is dropped at the end. Skips with exit code 0 when psql
or a server is unavailable.
"""

from __future__ import annotations

import os
import secrets
import shlex
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DIAGNOSTICS = SKILL_DIR / "references" / "diagnostics.sql"
SEED = SKILL_DIR / "tests" / "fixtures" / "seed.sql"
ADMIN_DB = os.environ.get("POSTGRES_REVIEW_ADMIN_DB", "postgres")
PSQL = shlex.split(os.environ.get("PSQL", "psql"))
FLAGS = ["-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-P", "pager=off"]


def run(args: list[str], stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        PSQL + FLAGS + args,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def psql_ok(args: list[str], stdin: str | None = None) -> tuple[int, str]:
    try:
        proc = run(args, stdin)
    except OSError as exc:  # psql is not installed, or the PSQL prefix cannot run
        return 127, str(exc)
    return proc.returncode, proc.stdout + proc.stderr


def section(output: str, check: str) -> str:
    """Return the output between one `== Dnn ... ==` header and the next."""
    lines = output.splitlines()
    headers = (i for i, line in enumerate(lines) if line.startswith(f"== {check} "))
    start = next(headers, None)
    if start is None:
        return ""
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("== D")), len(lines)
    )
    return "\n".join(lines[start:end])


def skip(reason: str) -> int:
    print(f"SKIP: {reason}")
    return 0


def main() -> int:
    if not PSQL:
        return skip("the PSQL command prefix is empty")
    if not DIAGNOSTICS.is_file() or not SEED.is_file():
        return skip("diagnostics.sql or the fixture is missing")
    code, out = psql_ok(["--version"])
    if code != 0:
        return skip("psql is not available; set PSQL to a command prefix to run this test")
    code, out = psql_ok(["-d", ADMIN_DB, "-c", "select 1"])
    if code != 0:
        return skip(f"cannot reach the admin database {ADMIN_DB!r}: {out.strip()[:200]}")

    dbname = "pg_review_selftest_" + secrets.token_hex(4)
    failures: list[str] = []

    def expect(label: str, condition: bool) -> None:
        print(f"  {'ok' if condition else 'FAIL'}: {label}")
        if not condition:
            failures.append(label)

    def script(path: Path) -> str:
        return path.read_text(encoding="utf-8")

    code, out = psql_ok(["-d", ADMIN_DB, "-c", f"create database {dbname}"])
    if code != 0:
        print(f"FAIL: cannot create scratch database: {out.strip()[:200]}")
        return 1
    try:
        code, out = psql_ok(["-d", dbname, "-f", "-"], script(SEED))
        expect("fixture loads", code == 0)
        if code != 0:
            print(out[:2000])
            return 1

        code, out = psql_ok(["-d", dbname, "-f", "-"], script(DIAGNOSTICS))
        expect("diagnostics.sql exits 0", code == 0)
        if code != 0:
            print(out[:4000])
            return 1

        s = {f"D{n:02d}": section(out, f"D{n:02d}") for n in range(1, 21)}
        expect("all twenty checks print a header", all(s.values()))

        expect("D01 names the scratch database", f"D01|{dbname}|" in s["D01"])
        d03 = s["D03"].splitlines()
        part = [line for line in d03 if line.startswith("D03|public|part_demo|")]
        fields = part[0].split("|") if len(part) == 1 else []
        expect("D03 sums the leaf partitions for a partitioned parent",
               len(part) == 1 and fields[3] == "partitioned"
               and fields[5] != "0 bytes" and fields[6] != "0 bytes")
        expect("D03 leaves partitions out of the table list", "part_demo_2024" not in s["D03"])
        empty = [line for line in d03 if line.startswith("D03|public|part_empty|")]
        expect("D03 shows 0 bytes for a partitioned table without partitions",
               len(empty) == 1 and empty[0].split("|")[5:7] == ["0 bytes", "0 bytes"])
        expect("D04 reports no_pk", "|no_pk|" in s["D04"])
        expect("D05 reports the unindexed foreign key", "child_bad_parent_id_fkey" in s["D05"])
        expect("D05 reports a foreign key that is not at the index front",
               "child_mid_parent_id_fkey" in s["D05"])
        expect("D05 keeps an indexed foreign key out of the report",
               "child_ok_parent_id_fkey" not in s["D05"])
        expect("D05 does not count an INCLUDE column as a search key",
               "child_inc_a_b_fkey" in s["D05"])
        expect("D05 does not count a BRIN index", "child_brin_parent_id_fkey" in s["D05"])
        expect("D05 accepts a trailing expression column",
               "child_expr_parent_id_fkey" not in s["D05"])
        expect("D06 reports the not-valid constraint", "no_pk_a_nn" in s["D06"])
        expect("D07 finds no invalid indexes", s["D07"].count("\n") == 0)
        d08 = s["D08"]
        expect("D08 reports the unused plain indexes", "child_bad_status_idx|" in d08
               and "child_bad_status_created_idx" in d08 and "ix_uniq_demo_email_created" in d08)
        expect("D08 keeps constraint-backed and standalone unique indexes out of the report",
               all(name not in d08 for name in ("parent_ok_code_key", "uq_parent_ok_code_live",
                                                "uq_uniq_demo_email")))
        d09 = s["D09"].splitlines()
        redundant = "child_bad_status_idx|f|CREATE INDEX child_bad_status_idx"
        expect("D09 reports the prefix-redundant index", redundant in s["D09"]
               and "child_bad_status_created_idx" in s["D09"])
        duplicates = [line for line in d09
                      if "|child_bad_status_inc|" in line and "child_bad_status_inc2" in line]
        expect("D09 reports duplicate INCLUDE indexes exactly once", len(duplicates) == 1)
        expect("D09 counts INCLUDE columns in any position",
               any("|inc_demo|inc_a_c|" in line and "inc_ab_c" in line for line in d09))
        inc_dupes = [line for line in d09 if "|inc_a_bc|" in line and "inc_a_cb" in line]
        expect("D09 treats INCLUDE order as irrelevant and reports the pair once", len(inc_dupes) == 1)
        expect("D09 never compares two different expression indexes",
               all("inc_expr_1" not in line and "inc_expr_2" not in line for line in d09))
        expect("D09 leaves the wider key index alone",
               all("|inc_demo|inc_ab_c|" not in line for line in d09))
        expect("D09 never reports a unique index as redundant",
               all("|uniq_demo|uq_uniq_demo_email|" not in line for line in d09))
        expect("D09 leaves non-prefix indexes alone", "child_bad_created_idx|" not in s["D09"]
               and "child_mid_status_parent_idx" not in s["D09"]
               and "child_ok_parent_idx" not in s["D09"]
               and "|uniq_demo|ix_uniq_demo_email_created|" not in s["D09"])
        expect("D10 lists the primary key index", "parent_ok_pkey|" in s["D10"])
        expect("D10 leaves system schemas alone", "pg_toast" not in s["D10"]
               and "pg_catalog" not in s["D10"])
        expect("D11 lists columns in order", "child_bad|3|status|text|" in s["D11"])
        expect("D12 lists constraints with their kind", "parent_ok_pkey|primary key|t" in s["D12"])
        d13 = s["D13"]
        expect("D13 flags timestamp, char, money, json, and serial",
               all(f"|child_bad|{col}|" in d13 for col in ("created_at", "note", "price", "payload", "id")))
        expect("D13 leaves identity columns alone", "|parent_ok|id|" not in d13)
        expect("D14 is opt-in", "skipped" in s["D14"])
        expect("D15 reports the mixed-case table", "|table|public|MixedCase" in s["D15"])
        expect("D16 reports the stray sequence only",
               "stray_seq" in s["D16"] and "child_bad_id_seq" not in s["D16"])
        expect("D17 reports the disabled trigger", "child_bad_noop|disabled" in s["D17"])
        expect("D18 reports the function", "demo_noop" in s["D18"])
        expect("D19 lists the scanned table", "|child_bad|" in s["D19"])
        expect("D20 skips without pg_stat_statements", "skipped" in s["D20"])

        code, out = psql_ok(["-d", dbname, "-v", "include_stats=1", "-f", "-"], script(DIAGNOSTICS))
        expect("diagnostics.sql exits 0 with include_stats=1", code == 0)
        d14 = section(out, "D14")
        expect("D14 reports the unchecked status column", "|child_bad|status|" in d14)
        expect("D14 leaves high-cardinality columns alone", "|parent_ok|code|" not in d14)
        expect("D14 leaves system schemas alone", "pg_catalog" not in d14)
        expect("D14 survives column names that break regex matching",
               "|odd_names|status$code|" in d14 and "ratio(x)" not in d14)

        code, out = psql_ok(["-d", dbname, "-v", "include_stats=0", "-f", "-"], script(DIAGNOSTICS))
        expect("diagnostics.sql exits 0 with include_stats=0", code == 0)
        expect("D14 is skipped when include_stats=0", "skipped" in section(out, "D14"))

        code, out = psql_ok(["-d", dbname, "-c", "select count(*) from child_bad"])
        expect("diagnostics changed no data", out.strip() == "3000")
    finally:
        code, out = psql_ok(["-d", ADMIN_DB, "-c", f"drop database {dbname}"])
        if code != 0:
            print(f"WARNING: could not drop scratch database {dbname}: {out.strip()[:200]}")

    if failures:
        print(f"FAILED: {len(failures)} check(s) failed: {failures}")
        return 1
    print("OK: diagnostics.sql self-test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
