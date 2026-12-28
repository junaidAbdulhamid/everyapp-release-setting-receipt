# EveryApp-inspired release setting receipt

Independent standalone portfolio exercise, not affiliated with or endorsed by EveryApp, not an integration, and not a claim that EveryApp lacks configuration readiness checks. EveryApp already documents the deployed manifest, presence of required settings, and the distinction between Gateway and app settings. This model explores how a user could receive a release-scoped checklist while migrating or updating an internal app.

## Run

Python 3.9+ standard library only.

- `python main.py demo.json` (exit 1; intentionally HOLD)
- `python -m unittest -v` (12 tests)

Exit 0: all required declarations confirmed. Exit 1: at least one required declaration held. Exit 2: invalid metadata input. No configuration writes, shell execution, network calls, secret access, or external app testing.

## Synthetic schema

The fixture is original, not EveryApp's actual manifest or API format. It provides:

- `app`, `target_release`: opaque exact identifiers of the app and target release.
- `requirements`: setting names, scopes (gateway/app), and boolean required flags for the target release.
- `observations`: app ID, release ID, name, scope, boolean presence. Each observation is a declared check of presence **in the context of this app and release**, even for a Gateway-level setting that might serve several apps. Release labels are never parsed or ordered; equality is the only current-evidence test.

No setting values are accepted. The checklist lists only metadata names and evidence categories. Duplicate keys and observations are rejected.

A target-release exact scope presence record is CONFIRMED or NOT_SET. If absent, an observed present record in the other scope is WRONG_SCOPE unless both scopes were intentionally declared. A historical observation in the expected scope is STALE_EVIDENCE if no better evidence exists; otherwise MISSING_EVIDENCE. Missing optional evidence is nonblocking. Unrelated observations never prove readiness.

## Demo

Fictional library app release v3 expects four required settings and one optional:
- CATALOG_REGION: confirmed app setting.
- NOTICE_SENDER: seen at app scope, expected Gateway; wrong scope.
- REPORT_FORMAT: present for another app only, so missing evidence.
- SUMMARY_SERVICE: old v2 observation only, stale evidence.
- WELCOME_THEME: optional missing evidence, nonblocking.

Result: 1 required confirmed, 3 required held, 1 optional unconfirmed; HOLD.

This checks supplied metadata only. It cannot authenticate observations, establish current presence independently, verify configuration values, test a service or connection, prove authorization, or establish actual deployment health. It does not read secret values. Do not provide secrets as labels or input data. A READY result is conditional on a complete trustworthy manifest/evidence capture; real readiness requires appropriate product checks.

## Public context (checked December 28, 2026)

- https://www.ycombinator.com/companies/everyapp (YC F26, team size 2, open source self-hosted apps)
- https://www.ycombinator.com/companies/everyapp/jobs (YC lists no roles; no internship verified)
- https://everyapp.com/docs/agent/apps (install/update, configure, and status)
- https://everyapp.com/docs/agent/secrets (Gateway versus app scope)
- https://github.com/every-app/every-app/releases/tag/gateway-v0.5.0 (Dec. 16 release)
- https://github.com/every-app/every-app/commits (Dec. 22 recent activity)
