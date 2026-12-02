# StudyBuddy — Architecture Decisions

**Status:** Approved by project owner on 2026-12-02  
**Implementation branch:** development

## Confirmed decisions

- **Frontend:** React + TypeScript
- **Database:** MongoDB Atlas
- **Scope:** Complete ecosystem
- **UI direction:** Minecraft-inspired

## Product and visual direction

The interface should feel like a friendly pixel-art game world rather than a generic admin dashboard. Use forest greens, purple/lavender and pink accents, parchment-like surfaces, pixel borders, inventory-inspired cards, game-like avatars, study progression, and rankings. Keep text readable, navigation predictable, and layouts responsive. The visual theme must not compromise accessibility or usability.

## Target system shape

- React + TypeScript client, built with Vite.
- Python + FastAPI backend; retain useful existing Python business logic while migrating behind tested API contracts.
- MongoDB Atlas for durable application data.
- Socket.IO for realtime presence, room chat, and collaborative study events.
- WebRTC for audio, video, and screen sharing; production deployment requires TURN configuration.
- Gemini integration behind a provider/service boundary for AI study tools.
- Redis may be introduced for distributed matchmaking, rate limiting, and Socket.IO coordination when deployment requires it; it is not a mandatory dependency in the initial scaffold.

## Data and migration principles

- Do not connect production credentials or perform a destructive migration during scaffolding.
- Define document schemas and indexes before moving existing user/room data.
- Keep secrets in environment variables; commit only safe placeholders in `.env.example`.
- Preserve the existing SQLite implementation as a legacy reference until feature parity and migration checks are complete.
- Use explicit API contracts and server-side authorization for every protected operation.

## Complete ecosystem scope

The target product includes accounts and profiles, study rooms, consent-based subject matchmaking, realtime chat/presence, audio/video/screen sharing, collaborative notes/whiteboard, focus sessions, validated study history and progression, file sharing, AI Q&A/summaries/quizzes/study plans, notifications, and moderation/safety controls. Delivery is phased; this list is the product scope, not a claim that all modules already exist.

## Initial delivery sequence

1. Foundation: React/Vite client, FastAPI service package, MongoDB connection lifecycle, configuration, health endpoint, and developer documentation.
2. Security: authentication, authorization, validation, rate limiting, and tests.
3. Core learning workflows: profiles, rooms, matchmaking, chat, focus, notes, and uploads.
4. Collaboration: WebRTC, screen share, shared notes/whiteboard.
5. AI and progression: Gemini adapter, retrieval, quizzes, plans, achievements, and rankings.
6. Production readiness: observability, deployment, backups, migration/rollback, and CI.

## Not included in this first scaffold

- No change to the existing root `main.py` or legacy templates.
- No secrets, live database credentials, or production database writes.
- No claim of completed authentication, matchmaking, realtime, or AI functionality in the new app yet.
