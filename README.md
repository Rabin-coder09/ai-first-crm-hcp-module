# AI-First CRM – HCP Module (Log Interaction Screen)

An AI-first CRM module for pharmaceutical field representatives to log, edit, and manage
interactions with Healthcare Professionals (HCPs) — via a structured form **or** a natural
language conversational interface powered by a LangGraph agent.

---

## Overview

Field reps often forget to log interactions properly because structured forms are slow and
tedious. This module solves that by letting reps simply **describe** their visit in plain
English (or fill the form directly), while an AI agent extracts structured data, logs it to
the database, suggests follow-ups, and lets reps edit or search past interactions — all through
natural conversation.

### Key Features

- **Dual input modes**: structured form (left) + conversational AI chat (right), both writing
  to the same database.
- **LangGraph ReAct agent** backed by Groq LLMs, routing between 7 specialized tools.
- **Live dashboard stats**: total interactions, unique HCPs, sentiment breakdown.
- **Interaction history timeline** with sentiment-coded cards, avatars, and source tags
  (logged via form vs. via AI).
- **Full audit trail** for every create/edit action (compliance-friendly for pharma).
- **Toast notifications** and markdown-rendered AI replies for a polished UX.

---

## Tech Stack

| Layer            | Technology                                  |
|-------------------|----------------------------------------------|
| Frontend          | React (Vite) + Redux Toolkit                 |
| Backend           | Python + FastAPI                             |
| AI Agent Framework| LangGraph                                    |
| LLM Provider      | Groq API                                     |
| Database          | PostgreSQL (via SQLAlchemy)                  |
| Font              | Google Inter                                 |

> **Note on LLM model:** The assignment originally specified Groq's `gemma2-9b-it`. That model
> has since been **decommissioned by Groq**. Per Groq's own deprecation guidance, this project
> uses **`openai/gpt-oss-20b`** instead (the current recommended lightweight replacement in
> Groq's model lineup). This is a deliberate, documented substitution — see
> `backend/app/config.py`.

---

## LangGraph Agent & Tools

The LangGraph agent acts as the reasoning layer between a rep's natural language message and
the CRM database. It receives the conversation, decides which tool (if any) is needed, executes
it, and replies conversationally using the tool's result. It is built as a standard ReAct-style
graph: `agent → tool (if needed) → agent → reply`.

The agent has **7 tools** available (5 required minimum):

1. **`log_interaction_tool`** *(mandatory)* — Parses a free-text description of an HCP visit
   (topics, sentiment, outcomes, follow-ups, attendees) and creates a new interaction record.
2. **`edit_interaction_tool`** *(mandatory)* — Updates fields on an existing interaction
   (e.g. correcting sentiment, adding details) by interaction ID.
3. **`search_hcp_history_tool`** — Retrieves recent interaction history for a named HCP.
4. **`suggest_follow_up_tool`** — Generates AI-suggested next-step actions based on topics and
   sentiment.
5. **`extract_entities_tool`** — Pulls structured entities (materials shared, samples, sentiment
   cues) out of unstructured text, useful for pre-filling the form.
6. **`get_interaction_details_tool`** — Retrieves the full record for a specific interaction ID.
7. **`schedule_follow_up_tool`** — Attaches a concrete follow-up task to an existing interaction
   and logs it to the audit trail.

All tools read/write directly to Postgres via SQLAlchemy and log every action to an `audit_logs`
table.

---

## Project Structure

```
ai-crm-hcp-module/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── tools.py        # 7 LangGraph tools
│   │   │   └── graph.py        # LangGraph state graph + Groq LLM wiring
│   │   ├── routes/
│   │   │   ├── chat.py         # AI chat endpoint
│   │   │   └── interactions.py # CRUD endpoints
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── database/              # DB session setup
│   │   ├── config.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env                     # not committed — see setup below
└── frontend/
    ├── src/
    │   ├── app/store.js          # Redux store
    │   ├── features/             # Redux slices (interactions, chat, hcps, ui)
    │   ├── components/           # React UI components
    │   ├── api/axiosClient.js
    │   └── main.jsx
    └── package.json
```

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **PostgreSQL** (running locally or accessible remotely)
- A free **Groq API key** — https://console.groq.com/keys

---

## Setup Instructions

Choose the instructions matching your OS and whether you're using conda or plain Python venv.
Backend and frontend setup are the same across all platforms except for a few command syntax
differences noted below.

### 1. Clone the repository

```bash
git clone https://github.com/Rabin-coder09/ai-first-crm-hcp-module.git
cd ai-first-crm-hcp-module
```

---

### 2. Backend Setup

#### Option A — Using conda (Windows / macOS / Linux)

```bash
cd backend
conda create -n hcp-crm python=3.11 -y
conda activate hcp-crm
pip install -r requirements.txt
```

#### Option B — Using plain venv, Windows (PowerShell)

```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

#### Option B — Using plain venv, macOS / Linux

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

> If `pip install` fails on any single package, retry with:
> `pip install -r requirements.txt --no-cache-dir`

#### Configure environment variables

Create a file named `.env` inside `backend/` with the following content:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
GROQ_MODEL_ADVANCED=openai/gpt-oss-120b
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/hcp_crm
ENVIRONMENT=development
```

Replace `your_groq_api_key_here` and `your_password` with your actual Groq key and Postgres
password.

#### Set up the database

Make sure PostgreSQL is running locally, then create the database:

**Windows / macOS / Linux (any, via psql):**
```bash
psql -U postgres -c "CREATE DATABASE hcp_crm;"
```

Then run any provided migration/init script (or let SQLAlchemy's `create_all` handle it on
first run, depending on how your `database/db.py` is configured).

#### Run the backend

**Windows (PowerShell), conda or venv active:**
```powershell
uvicorn app.main:app --reload --port 8000
```

**macOS / Linux, conda or venv active:**
```bash
uvicorn app.main:app --reload --port 8000
```

Visit **http://127.0.0.1:8000/docs** to confirm the Swagger UI loads and shows the
`Interactions`, `HCPs`, and `AI Chat Assistant` sections.

---

### 3. Frontend Setup

Open a **new terminal window** (keep the backend running in the first one).

**All platforms (Windows / macOS / Linux):**

```bash
cd frontend
npm install
npm run dev
```

Visit **http://localhost:5173/** in your browser.

> The frontend expects the backend to be running at `http://127.0.0.1:8000` (configured in
> `src/api/axiosClient.js`). If you deploy the backend elsewhere, update the `baseURL` there.

---

### 4. Using the App

- Fill out the structured form on the left and click **Log Interaction**, **or**
- Type a natural description into the AI Assistant panel on the right, e.g.:
  > "Met Dr. Sharma today, discussed OncoBoost efficacy, she was very positive and wants a
  > follow-up meeting next week."
- Watch the AI parse it, call the appropriate tool, log it to the database, and confirm back
  to you — with the interaction appearing instantly in the **Recent Interactions** panel and
  the stats bar updating.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| `TypeError: Client.__init__() got an unexpected keyword argument 'proxies'` | Downgrade httpx: `pip install "httpx==0.27.2" --force-reinstall` |
| `model_decommissioned` error from Groq | Update `GROQ_MODEL` in `.env`/`config.py` to a currently supported model — check https://console.groq.com/docs/models |
| `ModuleNotFoundError: No module named 'app'` | You ran `uvicorn` from the wrong folder — `cd` into `backend/` first |
| Frontend `Failed to resolve import` errors | Run `npm install` again inside `frontend/` to ensure all packages are present |
| CORS errors in browser console | Confirm backend is running and `allow_origins=["*"]` is set in `main.py` (already configured) |

---

## Author's Note

This project was built as part of a technical assessment for an AI-First CRM HCP Module. All
LangGraph tools were implemented with real database read/write logic (not mocked), and the
Groq model configuration was updated mid-project after Groq decommissioned the originally
specified model — documented transparently above rather than hidden.