---
name: production-readiness
description: Use at review and ship, automatically for feature or architecture changes and on request for error handling, logging, crash reporting, or observability; verify errors reach production monitoring.
---

# Production Readiness

Errors that only reach a debug log are silent in production, however green the tests are.

## When to Use

`feature` and `architecture-change`: at `/review` (§1) and `/ship` (§2, §3). Else when the work is about error handling, crash reports or logging.

## Observability Checklist

### 1. Error Surface Audit (at `/review`)

For every `catch` / error-handling block in changed files:

| Check | Pass | Fail |
|-------|------|------|
| It logs | `Logger.error()`, `log.error()`, `crashReporter.capture()` | Empty `catch {}`, or only `/* TODO: add logging */` |
| Production sees it | Framework logger, crash reporter, structured stdout | `debugPrint()`, `print()`, debug-only `console.log` (gone in a release build); a local file only |
| One can act on it | Error type, operation, identifiers | `"error occurred"`, raw exception only |

Errors in login and permission code come first (`engineering_guardrails.md` §5.2a).

### 2. Log Sink Documentation (at `/ship`)

In the Work Log:

```
## Observability
- Error sink: [e.g., Sentry via Logger.error(), Crashlytics, stdout → CloudWatch]
- Health check: [e.g., /health endpoint, Firebase Vitals, uptime monitor]
- Rollback signal: [e.g., error rate > 2x baseline → revert]
```

The project has no production logging: write it as a Known Risk:
> "No production error reporting configured. Errors in catch blocks will be logged to stdout only. Risk: silent failures in release builds if stdout is not monitored."

Which tool, which alert limits and which dashboards: the team decides, not you.

### 3. Rollback Telemetry (at `/ship`)

The rollback plan (`engineering_guardrails.md` §12.5) says how operators see that a rollback is needed (alert, dashboard, manual check) and that it worked (error rate drops, health check passes).
