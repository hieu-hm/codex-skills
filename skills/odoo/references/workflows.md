# Odoo Workflows

## Module Inspection

Start with:

```powershell
python skills/odoo/scripts/inspect_odoo.py --root <repo-or-addon-path> --json
```

Then inspect the relevant addon:

- Manifest dependencies: `depends`, `data`, `demo`, `assets`, `installable`, `application`, `auto_install`, `license`.
- Python imports and model declarations.
- XML external IDs, inherited views, actions, menus, reports, and security records.
- Security files and record rules.
- Tests and migration directories.

## Common Test Commands

Prefer existing repo scripts. If there is no project-specific command, typical patterns are:

```powershell
python odoo-bin -d <db> --test-enable --stop-after-init -i <module>
python odoo-bin -d <db> --test-enable --stop-after-init -u <module>
python odoo-bin -d <db> --test-tags <tag-or-module> --stop-after-init
```

Use the exact command style supported by the detected Odoo version. Some commands, tags, config files, and enterprise paths vary.

## Security Review Checklist

- Confirm every new model has appropriate `ir.model.access.csv` rows.
- Confirm record rules do not leak cross-company, portal, public, or user-specific data.
- Avoid `sudo()` unless the access bypass is explicit and safe.
- Check controllers for `auth="public"`, `csrf=False`, unsafe methods, and trust in request parameters.
- Check computed fields and related fields for sensitive values exposed through views or API responses.

## Performance Checklist

- Avoid per-record searches/writes inside loops when batch operations are possible.
- Use recordsets and prefetch-friendly patterns.
- Check computed fields for expensive dependencies and unnecessary `store=True` or missing `store=True`.
- Avoid broad `search([])` in request paths.
- Verify indexes or SQL constraints for frequently searched fields.
- Measure with Odoo profiling or SQL logs when available instead of guessing.
- For SQL-level diagnosis, use `postgresql-debug.md` and tie every slow query back to the Odoo model, domain, rule, or compute path that produced it.

## View/XML Checklist

- Resolve `inherit_id` and XPath against the detected Odoo version.
- Verify `groups`, `domain`, `context`, and attrs/modifiers are valid for the target version.
- Keep external IDs stable.
- Update security and menu/action visibility together when adding business objects.
