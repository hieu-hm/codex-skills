# Zalo API Patterns

## Environment variables

Use environment variables instead of chat-visible secrets:

```text
ZALO_APP_ID=...
ZALO_SECRET_KEY=...
ZALO_OA_ACCESS_TOKEN=...
ZALO_OA_REFRESH_TOKEN=...
ZALO_API_BASE=https://openapi.zalo.me
```

## Preflight

Run:

```powershell
python scripts/zalo_env_check.py --profile oa
```

If a live API call fails because the token is expired, refresh with:

```powershell
python scripts/zalo_oa_refresh.py
```

Use `--show-secrets` only when the output is being captured into secure local storage. Do not paste that output into chat.

## Generic OA request

```powershell
python scripts/zalo_oa_request.py GET /v3.0/oa/profile
python scripts/zalo_oa_request.py POST /v3.0/oa/message/cs --json payload.json
```

The request helper defaults to:

- Base URL: `ZALO_API_BASE` or `https://openapi.zalo.me`
- Auth header: `access_token: $ZALO_OA_ACCESS_TOKEN`
- JSON content type for request bodies

Override with `--header`, `--auth-header`, or `--bearer` only when official docs for the endpoint require it.

## Send safety

- Prefer dry-runs and payload validation before sends.
- Do not auto-retry a send after a timeout unless the endpoint supports idempotency or the integration can reconcile duplicates.
- Record message request IDs and response IDs when available.
- For ZNS/ZBS/template sends, verify template approval, quota, consent, and allowed variables first.
