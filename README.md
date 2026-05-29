# 🤖 Agentic Support AI

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2-FF6F00?style=for-the-badge&logo=langchain&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)

**Intelligent Customer Support Platform powered by Autonomous AI Agents**

*Multi-agent orchestration · RAG with ChromaDB · Human-in-the-loop · LangGraph stateful graphs*

[Documentation](#architecture) · [Quick Start](#quick-start)

</div>

---

## 📋 Overview

**Agentic Support AI** is a production-ready, full-stack intelligent customer support platform that automates ticket triage, knowledge retrieval, and response generation using a multi-agent AI system orchestrated by **LangGraph**.

Instead of a single LLM call, the system deploys specialized autonomous agents that collaborate to produce accurate, context-aware support responses — with a **human-in-the-loop** approval step before any response is sent to customers.

### 🎯 Why Agentic?

| Traditional Support | Agentic Support AI |
|---|---|
| Manual triage & routing | Automatic classification by Triage Agent |
| Generic templated responses | RAG-powered personalized responses |
| No knowledge retrieval | ChromaDB vector search over KB |
| Agent writes from scratch | AI drafts, human reviews & approves |
| No audit trail | Full agent trace with confidence scores |

---

## ✨ Features

### 🧠 Multi-Agent System (LangGraph)
- **Supervisor Agent** — Orchestrates the workflow and routes between specialized agents
- **Triage Agent** — Classifies tickets by category, priority (critical/high/medium/low), and customer sentiment
- **Knowledge Retrieval Agent** — Semantic search over a ChromaDB knowledge base using `all-MiniLM-L6-v2` embeddings
- **Support Agent** — Generates empathetic, context-aware responses using RAG-augmented prompts
- **Stateful graph** with conditional edges, loop detection, and iteration limits

### 🔍 RAG Pipeline
- ChromaDB persistent vector store
- `sentence-transformers/all-MiniLM-L6-v2` embeddings (runs locally, no API cost)
- Configurable top-K retrieval with relevance threshold filtering
- Auto-seeded product knowledge base on first startup

### 🛡️ Human-in-the-Loop
- AI-generated responses require explicit approval before sending
- Agents can edit/modify the AI response inline
- Full agent trace visible per ticket (steps, confidence, reasoning, KB docs used)

### 📊 Dashboard & Analytics
- Real-time ticket queue with status filters
- KPI cards: open, in-progress, resolved, avg resolution time
- Interactive charts: 7-day area chart, category pie, priority bar
- Ticket detail view with full conversation thread

### 🔐 Authentication
- JWT-based auth (access token, 24h expiry)
- Role-based: `admin` / `agent`
- Auto-seeded admin user on first startup

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        React Frontend                            │
│         Dashboard · Ticket List · Ticket Detail · Analytics      │
└────────────────────────┬────────────────────────────────────────┘
                         │ REST API (JSON)
┌────────────────────────▼────────────────────────────────────────┐
│                      FastAPI Backend                             │
│  /api/auth  /api/tickets  /api/agents  /api/stats               │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                  LangGraph Workflow                               │
│                                                                  │
│  ┌──────────┐    ┌────────┐    ┌───────────────┐    ┌────────┐ │
│  │Supervisor│───▶│Triage  │───▶│Knowledge      │───▶│Support │ │
│  │ (router) │    │Agent   │    │Retrieval Agent │    │Agent   │ │
│  └──────────┘    └────────┘    └───────┬───────┘    └────────┘ │
│                                        │                         │
│                               ┌────────▼──────┐                 │
│                               │  ChromaDB RAG  │                │
│                               │ all-MiniLM-L6  │                │
│                               └───────────────┘                 │
└─────────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                       Data Layer                                 │
│          SQLite (dev)  ·  PostgreSQL (prod)  ·  ChromaDB         │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18 + TypeScript + Vite + TailwindCSS + shadcn/ui |
| **State / Data** | TanStack Query v5 + Zustand |
| **Backend** | Python 3.11 + FastAPI + Uvicorn |
| **Agent Orchestration** | LangGraph 0.2 + LangChain |
| **LLM** | OpenAI GPT-4o-mini (or Ollama locally) |
| **Vector DB** | ChromaDB (persistent) |
| **Embeddings** | sentence-transformers/all-MiniLM-L6-v2 |
| **Database** | SQLite (dev) / PostgreSQL (prod) |
| **Auth** | JWT (python-jose + passlib bcrypt) |
| **ORM** | SQLAlchemy 2.0 async + Pydantic v2 |
| **Containerization** | Docker + Docker Compose |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- OpenAI API key (or Ollama for local)
- Docker & Docker Compose (optional)

---

### Option A: Local Development

#### 1. Clone the repository
```bash
git clone https://github.com/amal-bouabid/agentic-support-ai.git
cd agentic-support-ai
```

#### 2. Backend setup
```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the backend
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Create the SQLite database automatically
- Seed the default admin user (`admin@support.ai` / `AdminPass123!`)
- Seed the knowledge base into ChromaDB

#### 3. Frontend setup
```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Access the app at **http://localhost:5173**

---

### Option B: Docker Compose (Recommended)

```bash
# 1. Clone
git clone https://github.com/amal-bouabid/agentic-support-ai.git
cd agentic-support-ai

# 2. Configure
cp backend/.env.example backend/.env
# Edit backend/.env — add OPENAI_API_KEY and SECRET_KEY

# 3. Launch all services
docker compose up --build

# Services:
# Frontend → http://localhost:3000
# Backend API → http://localhost:8000
# API Docs → http://localhost:8000/api/docs
# ChromaDB → http://localhost:8001
```

---

## 📁 Project Structure

```
agentic-support-ai/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph agents (triage, knowledge, support, supervisor)
│   │   ├── core/            # Config, DB, security, dependencies
│   │   ├── graph/           # LangGraph state schema + workflow definition
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── rag/             # ChromaDB retriever + knowledge base seeder
│   │   ├── routers/         # FastAPI routers (auth, tickets, agents, stats)
│   │   ├── schemas/         # Pydantic v2 request/response schemas
│   │   └── main.py          # FastAPI application entry point
│   ├── data/
│   │   └── knowledge_base.json   # Product KB (12 articles, auto-seeded)
│   ├── tests/               # Pytest tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Layout, tickets, agents, stats components
│   │   ├── hooks/           # TanStack Query hooks
│   │   ├── lib/             # Axios client, utilities
│   │   ├── pages/           # Dashboard, Tickets, TicketView, Analytics, Login
│   │   ├── store/           # Zustand auth store
│   │   └── types/           # TypeScript interfaces
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 🔌 API Reference

### Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Login with email/password → JWT |
| POST | `/api/auth/register` | Register new user |
| GET | `/api/auth/me` | Get current user |

### Tickets
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tickets` | List tickets (with filters) |
| POST | `/api/tickets` | Create new ticket |
| GET | `/api/tickets/{id}` | Get ticket detail + messages |
| PATCH | `/api/tickets/{id}` | Update ticket |
| DELETE | `/api/tickets/{id}` | Delete ticket |
| POST | `/api/tickets/{id}/messages` | Add message to conversation |

### Agents
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/agents/run` | Trigger full agentic workflow |
| POST | `/api/agents/approve` | Human-in-the-loop: approve/reject AI response |
| GET | `/api/agents/status/{id}` | Get agent trace for a ticket |

### Stats
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stats` | Full dashboard statistics |

Full interactive docs: **http://localhost:8000/api/docs**

---

## ⚙️ Configuration

All configuration is via environment variables. See `backend/.env.example` for the complete reference.

Key variables:

```bash
OPENAI_API_KEY=sk-...          # Required for LLM calls
SECRET_KEY=...                 # JWT signing secret (use 256-bit random)
LLM_MODEL=gpt-4o-mini          # or gpt-4o
USE_OLLAMA=false               # Set true + OLLAMA_BASE_URL for local LLM
EMBEDDING_MODEL=all-MiniLM-L6-v2  # Local embeddings (no API cost)
```

### Using Ollama (Free local LLM)
```bash
# Install and run Ollama
ollama pull llama3.2

# In backend/.env
USE_OLLAMA=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

---

## 🧪 Running Tests

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v
```

---

## 🗺️ Roadmap

- [ ] WebSocket real-time updates for ticket status
- [ ] Email notifications (SendGrid/Resend integration)
- [ ] Multi-language support (i18n)
- [ ] Slack / Teams integration for escalations
- [ ] Custom knowledge base upload UI (PDF/DOCX ingestion)
- [ ] SLA tracking and breach alerts
- [ ] Customer portal (public ticket submission)
- [ ] Alembic database migrations
- [ ] LangSmith tracing integration
- [ ] Prometheus metrics + Grafana dashboard

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with ❤️ using LangGraph, FastAPI, and React

**[⭐ Star this repo if you find it useful!](https://github.com/amal-bouabid/agentic-support-ai)**

</div>
