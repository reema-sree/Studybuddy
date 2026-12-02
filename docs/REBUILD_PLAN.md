# StudyBuddy Rebuild Plan

## Goal

Rebuild StudyBuddy into a reliable, secure, maintainable collaborative learning platform. Work happens on the `development` branch. The existing `main` branch is the stable reference and must not be changed as part of this rebuild.

## Current baseline

The repository currently contains a Python/FastAPI application with:
- FastAPI HTTP routes and python-socketio realtime events
- SQLite as the primary database, plus a separate optional MySQL implementation
- HTML templates, vanilla CSS, and vanilla JavaScript
- Email verification and password-reset flows with bcrypt password hashing
- Small study rooms, subject matchmaking, chat, and WebRTC signaling
- Focus timer, notes, study statistics/XP, file uploads, and optional Gemini-powered study assistance

The current implementation is a useful feature reference. Do not delete or replace it wholesale before the replacement feature is implemented and verified.

## Rebuild principles

1. Preserve `main`; all rebuild work is isolated on `development`.
2. Build in small, reviewable phases. Keep the app runnable after each phase.
3. Treat server-side authorization and validation as mandatory; never trust client-supplied user identity, room membership, XP, or statistics.
4. Keep secrets out of source control. Provide `.env.example` with variable names and safe placeholders only.
5. Add automated tests for critical behavior before broad refactors.
6. Document local setup, environment variables, database migrations, and deployment.
7. Do not introduce paid infrastructure or provider lock-in without documenting alternatives and required configuration.

## Proposed target architecture (confirm before major implementation)

| Layer | Proposed direction |
| --- | --- |
| Frontend | React + TypeScript + Tailwind CSS |
| API/backend | Python + FastAPI |
| Realtime | Socket.IO for presence, chat, and collaborative events |
| Voice/video | WebRTC with configurable TURN service |
| Persistence | MongoDB as a possible target; migration strategy must be designed before adoption |
| Cache/coordination | Redis only when needed for matchmaking, rate limiting, or multi-instance realtime |
| AI study tools | Provider adapter around Gemini initially; retrieval/knowledge features added behind tested interfaces |

These are proposals, not assumptions that existing data or functionality can be discarded. Confirm the final database and frontend choices before implementing migrations or replacing the UI.

## Phases and exit criteria

### Phase 0 — Baseline and product decisions
- Inventory the existing routes, Socket.IO events, templates, static assets, data model, and deployment configuration.
- Run or establish baseline syntax and test checks.
- Record current behavior and known defects.
- Confirm target frontend, database, deployment target, and MVP priorities.

**Exit:** A documented feature inventory, architecture decision record, and agreed MVP scope.

### Phase 1 — Foundation and security
- Establish application configuration, structured logging, health checks, and consistent error handling.
- Implement session/token authentication with server-side identity resolution.
- Enforce room membership checks on every room HTTP and realtime operation.
- Add request validation, rate limits for sensitive endpoints, and secure upload validation.
- Add database abstraction and migration strategy.

**Exit:** Auth, room authorization, and core API tests pass; secrets are environment-only.

### Phase 2 — Core study experience
- Accounts and profiles
- Study rooms and consent-based subject matchmaking
- Presence and chat
- Focus sessions and server-validated study history
- Notes and file sharing

**Exit:** Two or more users can complete the core study flow reliably.

### Phase 3 — Collaboration and AI
- WebRTC audio/video with configurable TURN
- Collaborative study tools (for example shared notes/whiteboard, based on agreed scope)
- AI Q&A, summaries, quizzes, and study plans through a provider adapter
- Usage limits, safe error handling, and observability for AI endpoints

**Exit:** Realtime collaboration and AI workflows have integration tests and documented configuration.

### Phase 4 — Frontend redesign
- Implement the approved design system and responsive layouts.
- Preserve accessibility, loading, empty, and error states.
- Connect screens to tested API contracts.

**Exit:** Main user journeys work on desktop and mobile viewports.

### Phase 5 — Release readiness
- CI checks, dependency review, security checks, backups, deployment guide, and smoke tests.
- Review migration and rollback procedures.
- Open a pull request from `development` to `main` only after review and explicit approval.

**Exit:** Documented, repeatable deployment with rollback and no known release-blocking defects.

## Initial security and reliability review items

These are code-review concerns to verify and address, not claims of a completed penetration test:
- Confirm authentication and room membership server-side for HTTP and Socket.IO.
- Remove permissive cross-origin settings or scope them to trusted origins.
- Make matchmaking cross-subject only with explicit user consent.
- Validate upload size, extension, MIME type, and file content; generate safe storage names.
- Validate and calculate XP/study statistics on the server.
- Protect AI endpoints with authentication, quotas/rate limits, and non-sensitive error responses.
- Configure TURN for production WebRTC rather than relying on public STUN alone.
- Ensure production database persistence is durable and backups are documented.

## Immediate next actions

1. Complete the route/event/data-model inventory from the existing code.
2. Add baseline tests for authentication, room membership, matchmaking, and study-stat updates.
3. Decide the frontend and database targets before creating a replacement application scaffold.
4. Implement the security foundation before adding new user-facing features.
