# Official Zalo Sources

Checked on 2026-06-03. Zalo documentation changes over time; verify with the official docs before production sends, quota assumptions, or endpoint changes.

## Core links

- Zalo for Developers documentation index: https://developers.zalo.me/docs
- OA OpenAPI overview: https://oa.zaloapp.com/home/function/extension?type=open-api
- OA OAuth v4 authorization guide: https://stc-developers.zdn.vn/docs/v2/official-account/bat-dau/xac-thuc-va-uy-quyen-cho-ung-dung-new
- OA API rate limits: https://developers.zalo.me/docs/official-account/phu-luc/gioi-han-toc-do-api
- ZNS documentation index: https://developers.zalo.me/docs/zalo-notification-service

## OAuth OA notes

The public Zalo OA OAuth guide currently documents:

- Token endpoint: `https://oauth.zaloapp.com/v4/oa/access_token`
- Method: `POST`
- Content type: `application/x-www-form-urlencoded`
- Header: `secret_key: <your_secret_key>`
- Authorization-code body fields: `code`, `app_id`, `grant_type=authorization_code`, and `code_verifier` when PKCE is used.
- Refresh-token body fields: `refresh_token`, `app_id`, `grant_type=refresh_token`.
- The refresh response includes `access_token`, `refresh_token`, and `expires_in`.
- OA access tokens are documented as short-lived, about 25 hours, so scheduled refresh should happen before expiry.

## Verification rules

- Use official Zalo pages, the Zalo API Explorer, or existing code generated from those docs as the source of truth.
- Treat community posts and third-party wrappers as hints only.
- Re-check endpoint-specific auth headers; OA APIs commonly use the `access_token` header, but individual APIs can differ.
- Re-check ZNS/ZBS template rules, message categories, and consent requirements before sending.
