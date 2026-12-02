# StudyBuddy development progress

Last updated: 2026-12-02

## Starting point

- Source: `reema-sree/Studybuddy`, default branch `main`.
- Existing app: FastAPI, Socket.IO, SQLite, HTML templates, CSS, and browser JavaScript.
- Local environment: Python 3.13 and Node.js 24; dependencies are isolated in `.venv`.
- The repo also has a parallel MySQL implementation. The first development phase will use `main.py` as the canonical backend while we assess what should be consolidated.

## Phase status

| Phase | Status | Notes |
| --- | --- | --- |
| 0. Repository and environment audit | Complete | Existing app and gaps documented in the project plan. |
| 1. Foundation and profiles | In progress | Isolated environment, configuration template, and persisted academic onboarding/profile editing are implemented. Google login, stronger session management, avatar editing, and age/consent safeguards remain. |
| 2. Minecraft-inspired UI | In progress | Home page now has an original CSS-built pixel forest scene and room entry flow; remaining pages still need a redesign. |
| 3. Consent-based matchmaking | In progress | Exact subject, education category, academic level, and understanding level are prioritized. Different understanding levels require a yes from every participant; declines continue waiting. Cross-subject proposals and late joining remain. |
| 4. Collaborative study rooms | In progress | Room creation and joining, room history, and Socket.IO join/chat/signaling are tied to verified account and room membership. WebRTC recovery, screen sharing, and broader session-state handling remain. |
| 5. Whiteboard and group quizzes | Partial | Gemini quiz generation exists; shared whiteboard and complete quiz workflow are absent. |
| 6. AI assistant and resources | Partial | Gemini endpoints exist when configured; notes depth, sourced search, and file-grounded answers are absent. |
| 7. Safety and moderation | Pending | No integrated moderation service or review workflow exists. |
| 8. XP, achievements, and leaderboards | Partial | Client-managed stats exist; server-verified study time and leaderboards are absent. |
| 9. Integration and verification | In progress | Focused auth, profile, matchmaking, room, socket, frontend, and package checks pass; critical features still need implementation and acceptance coverage. |
| 10. Deployment | Pending | Vercel adapter exists; production configuration and end-to-end verification remain. |

## Setup and external services

- `.venv` was created and the current `requirements.txt` dependencies were installed.
- `requests==2.32.0` was yanked; the pin was updated to `2.34.2` before completing setup.
- No API credentials were present during the audit. Gemini, email delivery, and TURN require credentials or an account before their live integrations can be verified.
- No custom ML model has been trained or evaluated.

## Verification

- `python -m unittest -v check_matchmaking`: 10 checks passed, including profile validation, exact-level matching, both-party flexibility consent, declined consent, academic-level isolation, authenticated access, three-person capacity, private room history, and socket chat.
- `python check.py`: passed; email delivery check skipped because credentials are not configured.
- `python check_frontend.py`: passed.
- `node --check static/js/app.js`: passed.
- Python source compilation: passed.
- `pip check`: passed.
- Local app smoke check: homepage and new stylesheet return HTTP 200.

## Known implementation risks

- Room and matchmaking identity now use the server account record. Other API routes, including AI endpoints and client-submitted study stats, still need authorization and server-side validation.
- Flexible-level choice is scoped to the active queue entry and resets if the subject or profile compatibility fields change. Matchmaking requires exact education category and normalized academic-level text; this conservative rule may reduce available matches until richer academic equivalency is added.
- Cross-subject proposals and late joining remain unimplemented.
- Study stats can be submitted by the client.
- The MySQL variant duplicates backend behavior and can drift from `main.py`.
