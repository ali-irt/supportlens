# SupportLens

> Observability platform for customer support chatbots — trace every conversation, classify intent, monitor performance.

## Architecture

```
supportlens/
├── backend/          # FastAPI + aiosqlite + Anthropic SDK
│   ├── main.py       # API routes
│   ├── llm.py        # LLM integration (chat + classification)
│   ├── models.py     # Pydantic models
│   ├── database.py   # SQLite async DB
│   └── seed.py       # 25 pre-classified seed traces
└── frontend/         # React + Recharts
    └── src/
        ├── components/  Dashboard, TraceTable, AnalyticsPanel, Chatbot
        └── utils/       api.js, format.js
```

## Quickstart

### Option A — Docker (recommended, single command)

```bash
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

### Option B — Local dev

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
REACT_APP_API_URL=http://localhost:8000 npm start
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chat` | Generate chatbot response |
| POST | `/traces` | Classify & store a trace |
| GET | `/traces?category=Billing` | List traces (optional category filter) |
| GET | `/analytics` | Aggregate stats |
| GET | `/health` | Health check |

## Design Decisions

### LLM Integration
- **Chatbot**: `claude-sonnet-4-20250514` with a focused system prompt for a SaaS billing support agent
- **Classifier**: Separate API call with a structured classification system prompt. Uses `max_tokens: 20` since we only need a category name. Primary-intent rule handles ambiguous multi-category messages.
- **Fallback**: If the LLM returns unexpected output, fuzzy matching catches near-misses before defaulting to `General Inquiry`

### Database
- SQLite via `aiosqlite` — zero-config, async-compatible, fully sufficient for this scale
- DB initialised and seeded at startup via FastAPI `lifespan`

### Frontend
- Single-page React app with two views: Dashboard and Support Chat
- Dashboard auto-refreshes after each chat interaction
- Category filter maintains state across refreshes

## Sample PR

A sample feature branch `feature/response-time-histogram` is open as a PR against `main` demonstrating:
- New `/analytics/histogram` endpoint returning response time distribution buckets
- BarChart panel added to the analytics overview
