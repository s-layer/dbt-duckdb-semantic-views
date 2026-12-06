# Changelog

All notable changes to this package will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

_No unreleased changes yet._

## [0.4.0] — 2026-12-06

### Added

- Downstream models can read a semantic view through `ref()`, either with standard SQL
  (`GROUP BY` dimensions, `AGG(metric)`, `WHERE` on a fact) or with the
  `SEMANTIC_VIEW(...)` construct. Integration tests cover both.
- Integration tests for `MATERIALIZATIONS` routing (the pre-aggregated table answers at its
  grain, the base table at other grains, and `explain_semantic_view` names the right one),
  pre- and post-hooks, the `drop` and `rename` macros, and switching a model from a view or
  table to a semantic view.

### Changed

- Moved to DuckDB 2.0. The package now needs `duckdb` 2.0.0 or 2.0.1 and extension
  `semantic_views >= 0.19.0`, the oldest build the community registry still installs on
  DuckDB 2.0. If you installed an older build, run `FORCE INSTALL semantic_views FROM
  community;` once. Extension `v0.15.0` onwards runs only on DuckDB 2.0, so stay
  on `v0.3.0` if you need DuckDB 1.5 (verified with extension `v0.14.2` on `duckdb 1.5.6`).
- Tested with `dbt-duckdb` 1.10.0 (with `dbt-core` 1.8) and 1.11.1 (with the latest
  `dbt-core`), on `duckdb 2.0.0` (where the community registry installs extension
  `v0.19.0`) and `duckdb 2.0.1` (extension `v0.21.0`).
- `require-dbt-version` is now `>=1.8.0`, the oldest `dbt-core` that `dbt-duckdb`
  1.10 installs with. It was `>=1.0.0`.
- From extension `v0.17.0`, `CREATE SEMANTIC VIEW` binds every table and member, so a
  model whose body names a missing table or column fails at `dbt run` instead of at
  query time.
- The README installs the package from git at a release tag, since it is not on the dbt
  Package Hub yet.

### Fixed

- A model that switches to `materialized='semantic_view'` from a table or view now drops
  the old relation. A semantic view does not share a namespace with tables and views, so
  `CREATE OR REPLACE SEMANTIC VIEW` left the old relation in place, and it shadowed the new
  semantic view in standard SQL (`AGG(...)` then failed with "function agg does not exist").

## [0.3.0] — 2026-06-09

### Changed

- Extension floor bumped to `semantic_views >= 0.10.2`. This build targets
  `duckdb == 1.5.3` (the community-extension build is duckdb-version-specific;
  `duckdb 1.5.2` builds do not load on `1.5.3` and vice-versa). The CI matrix
  now pins `duckdb==1.5.3` so it deterministically exercises the `v0.10.2` build.
- Verified end-to-end against extension `v0.10.2` on `duckdb 1.5.3`: the
  integration suite passes on the file-backed target, `list_semantic_views()`
  is populated, and the `CREATE OR REPLACE` idempotency re-run is clean.

### Breaking

- Extension `v0.10.0` removed primary-key auto-inference from catalog
  constraints. Every `TABLES(...)` entry must now declare an explicit
  `PRIMARY KEY (...)`. Consumers who relied on implicit PK inference under
  `semantic_views v0.9.x` must add an explicit `PRIMARY KEY` to each table
  before upgrading. The materialisation macro is unchanged — this is an
  extension-grammar requirement surfaced through the floor bump.

## [0.2.0] — 2026-05-18

### Changed

- Materialisation macro now issues an explicit `{{ adapter.commit() }}` after
  the `CREATE OR REPLACE SEMANTIC VIEW` statement, mirroring dbt-core's
  standard table/view materialisation shape. Required for compatibility with
  `semantic_views` extension v0.8.0+, where semantic-view DDL became fully
  transactional rather than autocommit. Without this commit, the DDL never
  lands in the on-disk catalog and `list_semantic_views()` returns empty.
  See: <https://s-layer.github.io/duckdb-semantic-views/explanation/transactional-ddl-and-limitations.html>
- Extension floor bumped to `semantic_views >= 0.9.0`. v0.9.0 includes the
  FQN-quoting fix in catalog storage — introspection queries now resolve
  `semantic_view('name', ...)` correctly without project-level quoting
  workarounds.

### Removed

- The "Known issue: dbt-duckdb ships a duckdb pre-release" workaround
  recommendation is no longer needed. Upstream `dbt-duckdb` 1.10.1 now
  resolves `duckdb` to the latest stable (currently 1.5.2) without a forced
  pre-release pin, so `INSTALL semantic_views FROM community` works against a
  default `pip install dbt-duckdb`. The CI matrix no longer pins
  `duckdb==1.5.2` explicitly.

### Migrating from v0.1.0

Consumers who applied the project-level workaround suggested for v0.1.0:

```yaml
# dbt_project.yml
quoting:
  database: false
  schema: false
  identifier: false
```

can now remove that block entirely. The extension v0.9.0 + macro v0.2.0
combination handles FQN quoting correctly under dbt's default `quoting:`
settings.

## [0.1.0] — 2026-05-01

### Added

- Initial release.
- `semantic_view` materialisation for `dbt-duckdb` backed by the
  `duckdb-semantic-views` DuckDB extension.
- `create.sql`, `drop.sql`, `rename.sql` lifecycle macros mirroring the
  shape of `Snowflake-Labs/dbt_semantic_view`.
