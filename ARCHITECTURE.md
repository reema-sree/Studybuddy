# StudyBuddy architecture

## Current implementation

StudyBuddy is a single Python service serving HTML templates and static assets. FastAPI handles HTTP routes, `python-socketio` handles room events and WebRTC signaling, and SQLite stores accounts, rooms, queue entries, and messages. The browser code lives in `static/js/app.js`; the server-rendered pages live in `templates/`.

`main.py` is the active SQLite backend. `main_mysql.py` is a parallel implementation with overlapping routes and behavior; avoid adding new features to both. Consolidate or remove the duplicate after its deployment use is understood.

## Current request flows

- Sign-in and registration use email/password, bcrypt hashes, an email verification code, and a random authentication token.
- Private room creation and joining use HTTP routes, then the browser opens `/study`.
- Matchmaking polls `/match/join-queue`. Exact subject, education category, academic level, and understanding level are prioritized; different understanding levels require every participant to accept through `/match/flexible-consent`. Queue writes run under a SQLite write transaction.
- Room creation, joining, and history require a verified account token and room membership. Socket.IO room entry verifies the account against the room member list, then derives display names from the account record.
- Chat and WebRTC signaling use Socket.IO. Join, chat, and signaling events are bound to the authenticated socket's room membership; this work does not yet secure every AI, stats, or notes endpoint.
- Gemini, email delivery, and TURN are optional environment-configured services.

## Data currently stored

The SQLite schema has `users`, `rooms`, `waiting_queue`, and `match_results` tables. Profiles, stats, and notes are JSON fields. The queue stores subject, education category, academic level, understanding level, and the user's per-search flexibility choice. Room members and message history are also JSON fields. This works for the current small codebase but makes reporting and per-topic analytics harder; study-session, moderation, quiz, and achievement records need explicit schemas as those phases are built.

## Target structure

Keep one integrated app and split responsibilities as the work grows:

```text
main.py                  FastAPI app composition and startup
studybuddy/auth.py       Account, session, and profile rules
studybuddy/matching.py   Compatibility, consent, queue, and room allocation
studybuddy/rooms.py      Membership, chat, study-session state
studybuddy/ai.py         Gemini provider adapter and request limits
studybuddy/safety.py     Moderation interfaces and review records
templates/               Accessible server-rendered pages
static/css/              Shared visual tokens and page styles
static/js/               Page-specific browser behavior
```

Move code into these modules only when a phase changes it; this structure is a direction, not a claim that those files already exist.

## Deployment and persistence

The repository includes a Vercel function adapter. The current Vercel database path is `/tmp/studybuddy.db`, which is ephemeral, and Socket.IO/WebRTC behavior needs production-specific verification. A production release needs persistent database and upload storage, a supported long-running realtime deployment, TLS, and TURN credentials. These are not configured yet.

## Safety constraints for future changes

- Verify account identity and room membership on every HTTP and socket action that changes state.
- Match same-subject students by default. Do not broaden subjects or academic levels without explicit consent from each participant.
- Keep room capacity enforced by the server, including simultaneous join attempts.
- Calculate study time on the server and write auditable session records.
- Do not send student files or conversation data to Gemini unless the feature clearly explains the processing and the user requests it.
- Keep private service credentials in environment variables and out of browser JavaScript.

See [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) for phase status and verified checks.
