# StudyBuddy

StudyBuddy is an in-progress collaborative learning platform. The existing app provides the first building blocks: email/password accounts, small study rooms, chat, WebRTC signaling, study notes, focus stats, and optional Gemini-powered study help.

The project is being rebuilt in phases around the supplied Minecraft-inspired visual direction. Features described in future phases are not complete yet; see [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) for current status.

## Features

- Email-based account flow with verification and password reset codes
- Private and matched study rooms for up to 3 students
- Socket.IO room presence, chat, file sharing, and WebRTC signaling
- 45-minute focus timer with local and server-synced study stats
- Notes history synced per signed-in user
- Optional Gemini-powered AI chat, summaries, quizzes, and study plans
- Optional TURN server configuration for cross-network video reliability

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | FastAPI, python-socketio |
| Database | SQLite by default, optional MySQL backend in `main_mysql.py` |
| Frontend | HTML templates, vanilla CSS, vanilla JavaScript |
| Auth | bcrypt password hashing, email verification codes |
| AI | Google GenAI SDK, configured with `GEMINI_KEY` |

## Local Setup

Create an isolated Python environment and install the project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add credentials only for the services you want to enable:

```env
GEMINI_KEY=your_gemini_key
GMAIL_USER=your_email@gmail.com
GMAIL_APP_PASSWORD=your_app_password
TURN_URL=turn:your-turn-server:3478
TURN_USERNAME=your_turn_username
TURN_PASSWORD=your_turn_password
```

Email can also be configured with Brevo or Resend:

```env
BREVO_API_KEY=your_brevo_key
BREVO_SENDER=verified_sender@example.com

RESEND_API_KEY=your_resend_key
RESEND_FROM=Study Buddy <verified_sender@example.com>
```

## Run The App

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:socket_app --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Verification

```powershell
.\.venv\Scripts\python.exe -m py_compile main.py main_mysql.py check.py check_frontend.py check_matchmaking.py
node --check static\js\app.js
.\.venv\Scripts\python.exe -m unittest -v check_matchmaking
.\.venv\Scripts\python.exe check.py
.\.venv\Scripts\python.exe check_frontend.py
.\.venv\Scripts\python.exe -m pip check
```

Prefer `.\.venv\Scripts\python.exe` so commands use the project's isolated dependencies.

## Project Structure

```text
.
|-- main.py                 # Primary FastAPI + SQLite app
|-- main_mysql.py           # Optional MySQL-backed variant
|-- requirements.txt        # Python dependencies
|-- check.py                # Backend verification script
|-- check_frontend.py       # Frontend/source verification script
|-- check_matchmaking.py    # Auth, matching, room-capacity, and socket regression checks
|-- DEVELOPMENT_PROGRESS.md # Phase status and verification notes
|-- ARCHITECTURE.md         # Current and target architecture
|-- .env.example            # Service configuration template
|-- templates/
|   |-- home.html
|   |-- login.html
|   |-- room.html
|   `-- study.html
`-- static/
    |-- css/style.css
    `-- js/app.js
```

## API And Socket.IO Notes

HTTP routes include:

- `GET /health`
- `GET /api/ice-config`
- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/verify-email`
- `GET /auth/profile`
- `POST /auth/save-profile`
- `POST /auth/forgot-password`
- `POST /auth/reset-password`
- `POST /room/create`
- `POST /room/join`
- `POST /match/join-queue`
- `POST /match/flexible-consent`
- `POST /match/leave-queue`
- `GET /chat/{room_code}`
- `GET /room/{room_code}/info`

Socket.IO events include:

- `join_room_signal`
- `leave_room_signal`
- `room-users`
- `user-left`
- `chat_message_socket`
- `new-message`
- `webrtc_offer`
- `webrtc_answer`
- `webrtc_ice_candidate`
