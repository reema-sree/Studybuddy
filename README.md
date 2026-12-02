# StudyBuddy

StudyBuddy is a collaborative learning world. The repository is being rebuilt in phases while preserving the original application as a legacy reference.

## Current development direction

- Frontend: React + TypeScript + Vite
- Backend: Python + FastAPI
- Database: MongoDB Atlas
- Realtime: Socket.IO
- Audio/video/screen sharing: WebRTC with production TURN configuration
- AI study tools: Gemini behind a service boundary
- UI: Minecraft-inspired pixel-art study world with responsive, accessible components

See [the rebuild plan](docs/REBUILD_PLAN.md), [architecture decisions](docs/ARCHITECTURE_DECISIONS.md), and [baseline audit](docs/BASELINE_AUDIT.md).

## Repository layout

```text
.
├── backend/                 # New FastAPI service
│   ├── app/core/            # Typed configuration
│   ├── app/db/              # MongoDB client lifecycle
│   ├── app/main.py          # API entrypoint and health route
│   ├── requirements.txt
│   └── .env.example
├── frontend/                # New React + TypeScript client
│   ├── src/
│   ├── index.html
│   └── package.json
├── docs/                    # Rebuild plan and architecture records
├── main.py                  # Legacy application (kept intact for migration reference)
└── templates/, static/      # Legacy UI (kept intact during transition)
```

## Run the new frontend

Requirements: Node.js 20+ and npm.

```bash
cd frontend
npm install
npm run dev
```

## Run the new backend

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

The API starts without MongoDB configured so the frontend and health route can be developed locally. Set a real `MONGODB_URI` and `MONGODB_DATABASE` in the backend environment to enable database connectivity. Never commit real credentials.

- Frontend: http://localhost:5173
- Backend health: http://localhost:8000/health
- API docs: http://localhost:8000/docs

## Legacy application

The original FastAPI/Socket.IO application remains at the repository root. Do not remove it until the replacement has feature parity, migration tests, and an approved cutover plan.

## Current status

The new frontend is an initial visual shell and the backend is a minimal service foundation. Authentication, persistence models, matchmaking, chat, WebRTC, AI workflows, and collaborative tools are not yet implemented in the new stack.
