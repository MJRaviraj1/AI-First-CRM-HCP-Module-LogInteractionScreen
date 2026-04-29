# AI-First CRM HCP Module

Full-stack Log Interaction Screen for a life-sciences CRM. Field representatives can log Healthcare Professional (HCP) interactions with either a structured form or an AI chat assistant.

## Stack

- Frontend: React, Redux Toolkit, Vite, Inter font
- Backend: FastAPI, SQLAlchemy
- Agent: LangGraph
- LLM: Groq `gemma2-9b-it` by default, optional `llama-3.3-70b-versatile`
- Database: PostgreSQL by default, MySQL-compatible SQLAlchemy URL supported

## Project Structure

```text
frontend/              React LogInteractionScreen
backend/               FastAPI API + LangGraph agent
database/schema.sql    SQL reference schema
docs/architecture.md   Technical concept and agent/tool design
```

## Backend Setup

```bash
cd backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set:

```text
GROQ_API_KEY=your_new_groq_api_token
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=postgresql+psycopg://crm_user:crm_password@localhost:5432/ai_crm
```

Run:

```bash
uvicorn app.main:app --reload --port 8000
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API Flow

1. Form save calls `POST /api/interactions`.
2. Chat log calls `POST /api/agent/chat`.
3. The LangGraph agent routes intent to tools such as `log_interaction`, `edit_interaction`, `suggest_followups`, `find_hcp_profile`, and `recommend_materials`.
4. Interaction data is normalized, summarized, persisted, and returned to the UI.

