# Study Session Agent

An adaptive study orchestration system built with **LangGraph**, **FastAPI**, **SQLite**, **ChromaDB**, and a **Next.js** frontend. The agent assesses knowledge, builds a mastery roadmap, curates study sources, waits for learner readiness, generates quizzes, reflects on outcomes, and routes learners to revise, advance, or increase difficulty based on quiz scores.

## Architecture

| Layer | Role |
|-------|------|
| **LangGraph state** | Short-term session memory (topic, quiz, score, reflections) |
| **SQLite** | Learner profiles, topic progress, quiz attempt history |
| **ChromaDB** | Cross-session summaries for long-term recall |
| **Tavily** | Source search for user-facing study materials |

### Agent flow

```
assess_knowledge → create_mastery_plan → curate_study_sources
    ↓ (learner studies sources and clicks Ready for quiz)
generate_quiz
    ↓ (learner submits answers)
evaluate_answers → reflect_on_teaching → update_learner_profile → decide_next_step
    ├─ score < 60  → revise_topic
    ├─ score 60–80 → next_topic
    └─ score > 80  → harder_difficulty
         ↓
    create_mastery_plan → curate_study_sources (loop)
```

## Project structure

```
langchain_proj/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry (CORS, lifespan, router)
│   │   ├── config.py
│   │   ├── api/routes.py        # REST endpoints
│   │   ├── agent/               # LangGraph state, nodes, graph, service
│   │   ├── db/                  # SQLite schema & helpers
│   │   ├── memory/              # ChromaDB vector store
│   │   ├── models/schemas.py    # Pydantic request/response models
│   │   └── tools/               # progress, profile, search tools
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── app/page.tsx             # Tutor workspace
│   ├── app/progress/page.tsx    # Weak topics & score history
│   └── lib/api.ts
├── .env.example
└── README.md
```

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys: `GROQ_API_KEY` or `OPENAI_API_KEY` for live LLM output; `TAVILY_API_KEY` is optional for richer source search

### 1. Environment

```bash
cp .env.example .env
# Edit .env with your keys
```

### 2. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

UI: http://localhost:3000

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/sessions` | Start a session and return a mastery plan plus sources |
| `POST` | `/sessions/{id}/ready` | Generate quiz questions after the learner studies |
| `POST` | `/sessions/{id}/answer` | Submit quiz answers |
| `GET` | `/sessions/{id}` | Get current session state |
| `GET` | `/learners/{id}/profile` | Learner profile, weak topics, score history |

## Running tests

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

Tests cover graph routing (score bands), SQLite tools, Tavily search (mocked), schema init, and API routes.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `LLM_PROVIDER` | No | `groq` (default) or `openai` |
| `GROQ_API_KEY` | Yes for Groq | Groq API key for live planning and quiz generation |
| `GROQ_MODEL` | No | Default: `llama-3.3-70b-versatile` |
| `OPENAI_API_KEY` | Yes for OpenAI | OpenAI API key if `LLM_PROVIDER=openai` |
| `TAVILY_API_KEY` | No | Tavily search for study sources |
| `OPENAI_MODEL` | No | Default: `gpt-4o-mini` |
| `SQLITE_PATH` | No | SQLite database path |
| `CHROMA_PATH` | No | ChromaDB persistence directory |
| `NEXT_PUBLIC_API_URL` | No | Backend URL for frontend |

Without an LLM key, the app uses deterministic fallback plans, sources, and quizzes so you can demo the flow locally.
