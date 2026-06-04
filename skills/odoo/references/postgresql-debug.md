# Odoo PostgreSQL Debugging

Use this reference when Odoo work requires `psql`, database state inspection, failed upgrade analysis, XML ID lookup, slow query diagnosis, or controlled data repair. Default to read-only inspection.

## Safety Rules

- Do not run `UPDATE`, `DELETE`, `INSERT`, `TRUNCATE`, `ALTER`, `DROP`, `REINDEX`, or `VACUUM FULL` unless the user explicitly asks for a DB write and confirms backup/restore readiness.
- Prefer fixing Odoo code, XML, data files, upgrade scripts, or ORM logic over direct DB changes.
- If direct repair is required, write a migration script or controlled SQL with transaction boundaries and rollback notes.
- Do not print DB passwords. Use env vars, `.pgpass`, or local secure config.
- Treat production DB access as high risk: confirm target DB name, host, environment, and read-only intent before connecting.

## Find Connection Details

Use:

```powershell
python skills/odoo/scripts/odoo_pg_config.py --root <repo-or-deploy-dir>
python skills/odoo/scripts/odoo_pg_config.py --config <odoo.conf> --json
```

Common Odoo config keys:

- `db_host`
- `db_port`
- `db_user`
- `db_password`
- `db_name`
- `dbfilter`

Also inspect Docker Compose, Kubernetes manifests, `.env`, CI variables, and Odoo.sh settings when present. Never assume `localhost` if Odoo runs in containers.

## Safe psql Session

Prefer a read-only transaction:

```sql
BEGIN READ ONLY;
SELECT current_database(), current_user, now();
-- inspection queries here
ROLLBACK;
```

Useful `psql` options:

```powershell
psql -h <host> -p <port> -U <user> -d <database>
psql "$env:DATABASE_URL"
```

Use `\x on` for wide rows, `\dt` to list tables, `\d <table>` for schema, and `\conninfo` to confirm the target.

## Model And Metadata Mapping

Odoo model names usually map to table names by replacing dots with underscores:

```text
sale.order -> sale_order
res.partner -> res_partner
account.move.line -> account_move_line
```

Confirm in metadata:

```sql
SELECT model, name, state
FROM ir_model
WHERE model = 'sale.order';

SELECT model, name, relation, ttype, store, compute
FROM ir_model_fields
WHERE model = 'sale.order'
ORDER BY name;
```

Find XML IDs:

```sql
SELECT module, name, model, res_id, noupdate
FROM ir_model_data
WHERE module = '<module>' AND name = '<xml_id>';
```

Find records by XML ID:

```sql
SELECT d.module, d.name, d.model, d.res_id
FROM ir_model_data d
WHERE d.complete_name = '<module>.<xml_id>';
```

`complete_name` may not exist in older or customized versions; fall back to `module` and `name`.

## Module And Upgrade Debugging

Check module state:

```sql
SELECT name, state, latest_version
FROM ir_module_module
WHERE name IN ('base', '<module>')
ORDER BY name;
```

Find recently changed views:

```sql
SELECT id, key, name, model, inherit_id, mode, active, write_date
FROM ir_ui_view
WHERE key ILIKE '%<module>%'
ORDER BY write_date DESC NULLS LAST
LIMIT 50;
```

Inspect record rules:

```sql
SELECT id, name, model_id, domain_force, active
FROM ir_rule
WHERE active IS TRUE
ORDER BY name;
```

For failed upgrades, correlate DB state with:

- manifest `data` order
- XML IDs in `ir_model_data`
- failed view inheritance and XPath targets
- `noupdate` records
- module dependencies and installed versions
- Odoo logs around registry reload and module loading

## Performance Debugging

Use DB evidence and map it back to ORM call sites:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT ...
```

If `pg_stat_statements` is enabled:

```sql
SELECT query, calls, total_exec_time, mean_exec_time, rows
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 20;
```

Check indexes before proposing new ones:

```sql
SELECT schemaname, tablename, indexname, indexdef
FROM pg_indexes
WHERE tablename = '<table>'
ORDER BY indexname;
```

Common Odoo causes:

- broad domains or `search([])` in request paths
- record rules adding expensive filters
- computed fields triggering large recompute
- per-record searches in loops
- missing index on custom frequently searched fields
- large `mail.thread`/chatter side effects
- multi-company or active/inactive filters changing query plans

## Direct Repair Criteria

Direct SQL repair is a last resort. Before writing SQL, require:

- target DB and environment confirmed
- backup or snapshot confirmed
- exact rows selected and reviewed
- transaction wrapper
- rollback plan
- follow-up Odoo module update or migration script when the fix must be reproducible
