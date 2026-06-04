# Odoo Versioning

Checked on 2026-06-04. Use official versioned Odoo documentation as the source of truth for public APIs, but verify behavior against local source code because custom forks and enterprise/community mixes are common.

## Determine the target version

Prefer concrete local evidence:

1. `odoo/release.py`: usually exposes `version_info`, `version`, and series values.
2. `odoo-bin --version`: useful when dependencies are installed.
3. Docker/CI/deployment tags: image tags often reveal major or saas/minor series.
4. Git branch names: useful but less reliable than source files.
5. Addon manifests: `version` in custom addon manifests often follows `<odoo_major>.<module_version>`, but this is not guaranteed.

If evidence conflicts, trust the runtime/source tree that will actually run the addon.

## Official Docs URL Pattern

Use versioned docs:

```text
https://www.odoo.com/documentation/<version>/developer/reference.html
https://www.odoo.com/documentation/<version>/developer/reference/backend/orm.html
https://www.odoo.com/documentation/<version>/developer/reference/backend/security.html
https://www.odoo.com/documentation/<version>/developer/reference/backend/testing.html
https://www.odoo.com/documentation/<version>/developer/reference/frontend.html
```

Examples of valid version path segments seen in official docs include `19.0`, `18.0`, `17.0`, `16.0`, `15.0`, and `14.0`. The official docs selector can also expose minor branches such as `19.2` or `19.3`; use the exact branch when the source/deployment says so.

## Compatibility Rules

- Do not use an example from `19.0` docs for a `16.0` addon without confirming the API in local source.
- Treat web client, assets, Owl components, registries, services, and JavaScript module syntax as especially version-sensitive.
- Treat report rendering, XPath targets, view inheritance, and action XML IDs as version-sensitive because upstream views change often.
- Treat ORM decorators, field parameters, compute behavior, context keys, and command tuple helpers as source-verified details in older versions.
- For pre-modern or heavily customized codebases, follow local patterns over newer documentation.

## Migration Work

Always write down:

- source version
- target version
- addons being migrated
- data migration scripts or upgrade utilities present
- changed upstream model/view/XML IDs
- tests or upgrade dry-runs performed

Never assume a migration is only mechanical text replacement.
