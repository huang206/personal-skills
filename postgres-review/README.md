# postgres-review

评审 PostgreSQL 数据库设计是否遵循最佳实践、找出问题与优化点，并给出带证据的修复方案。同时覆盖只读探查数据库和编写 `psql` 脚本的规范。

技能面向 LLM 的正文（`SKILL.md` 与 `references/`）用英文，本说明面向人，用中文。

## 来源

本技能为自研的蒸馏版本，不是整包导入。内容改编自两个上游：

- [`timescale/pg-aiguide`](https://github.com/timescale/pg-aiguide)（commit `1aef6e4`，Apache-2.0）：表设计、迁移安全、库探查三个技能。
- [`supabase/agent-skills`](https://github.com/supabase/agent-skills)（commit `c9be0e9`，MIT）：`supabase-postgres-best-practices` 的 schema、查询、数据访问、监控四类规则。

上游中与通用 PostgreSQL 无关的部分已剔除：行级安全策略、Supabase 连接池、`pg_cron` 与 `pgmq` 队列、PostGIS、pgvector、TimescaleDB。

许可分两层：自写部分（`SKILL.md`、`references/diagnostics.sql`、`tests/`、本文件）和改编自 Supabase 的规则采用 MIT，见 [LICENSE](LICENSE)；`references/design-checklist.md`、`references/migration-safety.md`、`references/exploration.md` 因含改编自 pg-aiguide 的内容，整个文件沿用 Apache-2.0，见 [LICENSE.apache-2.0](LICENSE.apache-2.0)。划分依据与两个上游的声明原文见 [NOTICE](NOTICE)。

## 目录结构

```text
postgres-review/
├── SKILL.md                        # 评审流程（8 步）、脚本规范、只读守卫、opencode / agy 映射
├── README.md                       # 本说明
├── LICENSE                         # MIT（自写部分与改编自 Supabase 的规则）
├── LICENSE.apache-2.0              # Apache-2.0（含 pg-aiguide 改编内容的三个参考文件）
├── NOTICE                          # 上游来源、许可划分与声明
├── references/
│   ├── design-checklist.md         # 设计检查表：键、约束、类型、状态列、JSON、命名、索引、分区、访问模式
│   ├── diagnostics.sql             # 只读诊断 D01-D20，只读目录与统计信息
│   ├── exploration.md              # 未知库的定向与下钻查询、psql 约定、查询预检
│   └── migration-safety.md         # DDL 锁级别、安全变更模式、演练、回滚、迁移工具注意事项
└── tests/
    ├── fixtures/seed.sql           # 预埋违规的测试 schema
    └── selftest.py                 # 自检：建临时库、灌入 fixture、跑诊断、断言违规被报出
```

## 评审流程

1. 先读项目自己的约定（`AGENTS.md`、数据模型文档）。已书面记录的设计决定按"接受的权衡"处理，不当作缺陷。
2. 找到连接方式。优先用凭据留在环境里的命令，例如 `docker compose exec -T db sh -c 'exec psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'`。
3. 开只读会话：`default_transaction_read_only = on`，加 `statement_timeout` 与 `lock_timeout`；脚本与输出都放在临时目录，不写进仓库。
4. 取证据：`pg_dump --schema-only`、`diagnostics.sql` 输出、应用代码里的查询模式。
5. 对照检查表逐表评审，再解读运行时统计（零扫描索引、顺序扫描热点、死元组）。
6. 输出按 P1 / P2 / P3 排序的 findings，每条带证据、影响、修复、修复风险与验证方法；另列"已核实无误"、"接受的权衡"、"未评估"。
7. 用 `explain (analyze, buffers)` 做优化前后的对比。
8. 改表走项目自己的迁移工具，每条 DDL 先按 `migration-safety.md` 分类。

## 运行诊断脚本

```sh
# 直连
psql -X -q -v ON_ERROR_STOP=1 -P pager=off -d <db> -f <skill-dir>/references/diagnostics.sql

# Docker Compose：脚本经标准输入传入，不依赖 bind mount，凭据留在容器内
docker compose exec -T <db-service> sh -c 'exec psql -X -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f -' \
  < <skill-dir>/references/diagnostics.sql
```

- 每个检查输出一个 `== Dnn 名称 ==` 标题，结果行带 `check` 列，可用 `grep D05` 单独取出一组。
- D14 读取 `pg_stats` 的采样值，默认跳过，需加 `-v include_stats=1`；D20 需要 `pg_stat_statements`。
- 脚本自带只读事务与超时，只读目录和统计信息，不读行数据。

## 自检

需要一个能连上 PostgreSQL 13 及以上、且有建库权限的 `psql`。连接参数使用 libpq 的标准环境变量（`PGHOST`、`PGPORT`、`PGUSER`、`PGPASSWORD`）。

```sh
python3 postgres-review/tests/selftest.py

# psql 不在 PATH 上时，用 PSQL 指定命令前缀
PSQL="docker exec -i <container> psql -U postgres" python3 postgres-review/tests/selftest.py
```

自检会新建一个临时库，灌入预埋了缺主键、外键无索引、未校验约束、不推荐的列类型、冗余索引、游离序列、禁用触发器等违规的 fixture，跑两遍诊断脚本（含与不含 D14）并断言违规被报出、反向对照没有被误报，最后删掉临时库。`psql` 不可用时打印 `SKIP` 并以 0 退出。

验证记录：PostgreSQL 17.5 全部通过；其他大版本未测。

## 环境要求

- `psql` 客户端与 PostgreSQL 13 及以上的服务端。
- 评审不需要额外的 Python 包；`tests/selftest.py` 只依赖标准库。
