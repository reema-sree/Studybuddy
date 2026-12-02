# Baseline Audit — StudyBuddy

**Scope:** Initial static review of the current main.py, README.md, and requirements.txt. This is not a penetration test, runtime test, or complete review of every route and frontend interaction.

## Current implementation snapshot

- FastAPI application wrapped by python-socketio ASGI.
- SQLite database initialized in the application; a separate MySQL variant also exists.
- HTML templates and static JavaScript/CSS frontend.
- bcrypt password hashing and email verification/reset-code flows.
- Study rooms, matchmaking queue, chat, WebRTC signaling, focus tracking, notes, uploads, and optional Gemini integration.

## Risks to validate and address

| Area | Review concern | Required engineering action |
| --- | --- | --- |
| Identity | Some operations appear to accept identity values supplied by the browser. | Resolve the authenticated user from a server-validated session/token; ignore client identity claims. |
| Room access | Room membership checks need to be consistent across HTTP and Socket.IO. | Centralize authorization and require it for every read, write, and realtime event. |
| Matchmaking | Cross-subject fallback needs explicit user consent. | Make same-subject matching the default; request and persist consent before cross-subject matching. |
| CORS | Socket.IO is configured with wildcard origins. | Configure an explicit allowlist for deployed frontend origins. |
| AI endpoints | AI calls need abuse controls and safe failure behavior. | Require authentication, enforce quotas/rate limits, validate inputs, and avoid exposing provider errors or secrets. |
| Study stats / XP | Browser-submitted progress values must not be treated as authoritative. | Derive elapsed time and awards server-side, with idempotency and reasonable limits. |
| Uploads | Upload handling needs strict validation. | Enforce size limits, allowlisted types, content checks, generated filenames, and safe download authorization. |
| WebRTC | Public STUN-only fallback is not sufficient for dependable production connectivity. | Configure and test TURN; keep credentials server-managed and short-lived where supported. |
| Persistence | SQLite and ephemeral deployment storage may not provide durable multi-instance persistence. | Choose a production database and define backups, migrations, and restore testing before deployment. |

## Test baseline to establish

1. Registration, login, logout/session expiry, verification, and password reset.
2. Unauthenticated access to protected endpoints is rejected.
3. User A cannot read, join, or signal inside User B's private room.
4. Socket.IO events enforce the same identity and room authorization as HTTP.
5. Matchmaking does not cross subjects without explicit consent.
6. Study duration and XP cannot be inflated by changing browser payloads.
7. Uploads reject oversized, disallowed, and malformed files.
8. AI endpoints enforce authentication and usage limits.
9. WebRTC signaling works only for authorized room participants.

## Review limitations / open questions

- Full route-by-route and event-by-event review is still required.
- Existing automated checks must be run in a reproducible environment; this GitHub review did not execute the application.
- Product decisions remain open: React/TypeScript versus retaining the current frontend, MongoDB versus relational persistence, hosting target, and exact MVP collaboration features.
- No migration or destructive refactor should begin until these decisions and the existing data requirements are understood.