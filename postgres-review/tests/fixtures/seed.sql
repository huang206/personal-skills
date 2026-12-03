-- Fixture for tests/selftest.py: a schema with known violations.
-- Every expected object in selftest.py is created here. Run on an empty
-- scratch database only; the self-test drops that database afterwards.

create table parent_ok (
  id bigint generated always as identity primary key,
  code text not null unique
);

-- Violations: serial id, unindexed foreign key, json, timestamp without time
-- zone, char(n), money, a text status with no check constraint, a disabled
-- trigger, and an index made redundant by a wider one.
create table child_bad (
  id serial primary key,
  parent_id bigint references parent_ok(id),
  status text,
  payload json,
  created_at timestamp,
  note char(5),
  price money,
  amount numeric(10, 2)
);
create index child_bad_status_idx on child_bad (status);
create index child_bad_status_created_idx on child_bad (status, created_at);
create index child_bad_created_idx on child_bad (created_at);

-- Controls for D05: an indexed foreign key (must not be reported) and a
-- foreign key that sits in a composite index but not at its front (reported).
create table child_ok (
  id bigint generated always as identity primary key,
  parent_id bigint not null references parent_ok(id)
);
create index child_ok_parent_idx on child_ok (parent_id);

create table child_mid (
  id bigint generated always as identity primary key,
  status text,
  parent_id bigint references parent_ok(id)
);
create index child_mid_status_parent_idx on child_mid (status, parent_id);

-- Violation: no primary key, and a check constraint left not valid.
create table no_pk (a text, b text);
alter table no_pk add constraint no_pk_a_nn check (a is not null) not valid;

-- Violation: a sequence that owns nothing and is owned by nothing.
create sequence stray_seq;

-- Violation: a quoted mixed-case table name.
create table "MixedCase" (id integer primary key);

-- Violation: a function without a fixed search_path, used by a disabled trigger.
create function demo_noop() returns trigger language plpgsql as $$
begin
  return new;
end $$;
create trigger child_bad_noop before insert on child_bad
  for each row execute function demo_noop();
alter table child_bad disable trigger child_bad_noop;

insert into parent_ok (code)
select 'c' || g from generate_series(1, 50) g;

insert into child_bad (parent_id, status, payload, created_at, note, price, amount)
select (g % 50) + 1,
       (array['new', 'done', 'failed'])[1 + g % 3],
       '{}',
       now(),
       'abc',
       1.5,
       1.5
from generate_series(1, 3000) g;

analyze;

-- Control for D14: one column name breaks naive regex matching and carries a
-- check constraint (must not be reported); its neighbor has no check (reported).
create table odd_names (
  id integer primary key,
  "ratio(x)" text not null check ("ratio(x)" in ('a', 'b')),
  "status$code" text
);
insert into odd_names
select g, 'a', case when g % 2 = 0 then 'x' else 'y' end
from generate_series(1, 60) g;

-- Controls for D05: an INCLUDE column is not a search key (reported), a BRIN
-- index cannot serve foreign key lookups (reported), and an expression column
-- after the foreign key columns does not hide a covering index (not reported).
create table parent_pair (a bigint, b bigint, primary key (a, b));
create table child_inc (
  id bigint generated always as identity primary key,
  a bigint,
  b bigint,
  foreign key (a, b) references parent_pair(a, b)
);
create index child_inc_a_inc_b on child_inc (a) include (b);

create table child_brin (
  id bigint generated always as identity primary key,
  parent_id bigint references parent_ok(id)
);
create index child_brin_parent_brin on child_brin using brin (parent_id);

create table child_expr (
  id bigint generated always as identity primary key,
  parent_id bigint references parent_ok(id),
  code text
);
create index child_expr_parent_expr on child_expr (parent_id, lower(code));

-- Controls for D08 and D09: a partial unique index is never "unused", a unique
-- index is not made redundant by a wider plain index, and two equal INCLUDE
-- indexes are duplicates of each other.
create unique index uq_parent_ok_code_live on parent_ok (code) where code is not null;

create table uniq_demo (
  id bigint generated always as identity primary key,
  email text,
  created_at timestamptz
);
create unique index uq_uniq_demo_email on uniq_demo (email);
create index ix_uniq_demo_email_created on uniq_demo (email, created_at);

create index child_bad_status_inc on child_bad (status) include (created_at);
create index child_bad_status_inc2 on child_bad (status) include (created_at);

-- Control for D03: a partitioned parent reports the summed size of its leaves.
create table part_demo (id bigint, d date) partition by range (d);
create table part_demo_2024 partition of part_demo
  for values from ('2024-01-01') to ('2025-01-01');
create index part_demo_id_idx on part_demo (id);
insert into part_demo select g, date '2024-06-01' from generate_series(1, 2000) g;

-- Controls for D09: INCLUDE columns count in any position, INCLUDE order does
-- not matter, and two different expression indexes are never duplicates.
create table inc_demo (a int, b int, c int, d text);
create index inc_a_c on inc_demo (a) include (c);
create index inc_ab_c on inc_demo (a, b) include (c);
create index inc_a_bc on inc_demo (a) include (b, c);
create index inc_a_cb on inc_demo (a) include (c, b);
create index inc_expr_1 on inc_demo (lower(d));
create index inc_expr_2 on inc_demo (upper(d));

-- Control for D03: a partitioned table without partitions reports 0, not NULL.
create table part_empty (id bigint, d date) partition by range (d);

analyze;
select count(*) from child_bad;  -- one sequential scan for D19
