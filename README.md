# 🎯 Voice-to-Agile: AI-Powered Requirements Engineering Platform

> Transform spoken or written requirements into complete Agile backlogs with user stories, acceptance criteria, compliance mappings, and dependency graphs.

**Outskill AI Engineering Fellowship — Cohort 3 Capstone Project**

## 🏗️ Architecture

7-agent LangGraph pipeline with 3 human approval gates:

```
[Input] → Agent 1 (Intake) → Agent 2 (RAG) → Agent 3 (Elicitation) → [Gate 1]
    → Agent 4 (Skeleton) → [Gate 2] → Agent 5 (Expansion) → [Gate 3]
    → Agent 6 (Compliance) → Agent 7 (Dependencies) → [Export]
```

## 📋 Tech Stack

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11.9 | Runtime |
| LangGraph | 0.2.0 | Multi-agent orchestration |
| LangChain | 0.3.0 | LLM chain construction |
| OpenAI GPT-4o-mini | — | LLM processing |
| ChromaDB | 0.5.0 | Vector storage for RAG |
| Sentence Transformers | 2.2.0 | all-MiniLM-L6-v2 embeddings |
| Streamlit | 1.40.0 | Web UI |
| SQLite | built-in | Session persistence |
| Pydantic | 2.8.0 | Data validation (14 models) |

## 🚀 Quick Start (Windows)

### Step 1: Prerequisites
- Python 3.11.x installed ([python.org](https://python.org))
- OpenAI API key ([platform.openai.com](https://platform.openai.com))

### Step 2: Setup
```powershell
# Clone or extract the project
cd voice-to-agile

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure
```powershell
# Copy example environment file
copy .env.example .env

# Edit .env with your API key (use Notepad or any editor)
notepad .env
# Set: OPENAI_API_KEY=sk-your-actual-key-here
```

### Step 4: Initialize Knowledge Base
```powershell
python -c "from rag.embeddings import RAGStore; s = RAGStore(); result = s.ingest(clear_existing=True); print(result)"
```

### Step 5: Validate Setup
```powershell
python validate.py
```

### Step 6: Run the Application
```powershell
streamlit run ui/app.py
```

The app will open at **http://localhost:8501**

## 🗂️ Project Structure

```
voice-to-agile/
├── ui/                    # Streamlit UI (4 pages)
│   ├── app.py             # Multi-page router
│   ├── page_input.py      # Text/Voice/Document input
│   ├── page_pipeline.py   # Agent progress + gates
│   ├── page_explorer.py   # Backlog tree view
│   └── page_export.py     # XLSX + JSON export
├── models/                # Data models
│   ├── schemas.py         # 14 Pydantic models
│   └── state.py           # AgentState TypedDict
├── database/              # Persistence
│   ├── schema.sql         # 9 SQLite tables
│   └── db.py              # DatabaseManager CRUD
├── agents/                # AI agents (7 + transcriber)
│   ├── intake.py          # Agent 1: ProblemBrief extraction
│   ├── rag_retrieval.py   # Agent 2: RAG context enrichment
│   ├── elicitation.py     # Agent 3: Clarification questions
│   ├── skeleton.py        # Agent 4: Backlog skeleton
│   ├── expansion.py       # Agent 5: Story expansion + AC
│   ├── compliance.py      # Agent 6: Compliance mapping
│   ├── dependencies.py    # Agent 7: Dependency graph
│   └── transcriber.py     # Voice transcription (Whisper)
├── orchestration/         # Pipeline
│   ├── graph_builder.py   # LangGraph StateGraph
│   ├── human_gates.py     # 3 approval gates
│   └── runner.py          # PipelineRunner API
├── rag/                   # RAG pipeline
│   ├── chunker.py         # Document chunking
│   ├── embeddings.py      # ChromaDB + SentenceTransformer
│   └── retriever.py       # Similarity search
├── guardrails/            # Safety
│   ├── input_guard.py     # Input validation
│   ├── output_guard.py    # Output validation
│   └── content_filter.py  # Content moderation
├── evaluation/            # Quality
│   ├── llm_judge.py       # LLM-as-Judge scoring
│   ├── rag_metrics.py     # RAG evaluation metrics
│   └── reports.py         # Report generation
├── export/                # Export
│   └── xlsx_export.py     # RTM Excel generation
├── config/                # Configuration
│   └── settings.py        # Unified config module
├── data/                  # Runtime data
│   └── knowledge_base/    # RAG source documents
│       ├── agile_practices.md
│       ├── hipaa_controls.md
│       ├── soc2_controls.md
│       ├── gdpr_articles.md
│       └── iso27001_controls.md
├── requirements.txt       # Python dependencies
├── validate.py            # Pre-deployment validation
└── .env.example           # Environment template
```

## 🔐 Security

- API keys stored in `.env` (never committed to git)
- `.gitignore` excludes all sensitive files
- Input guardrails detect prompt injection and PII
- Output guardrails validate LLM responses
- Parameterized SQL queries prevent injection
- PRAGMA foreign_keys enforced in SQLite

## 📊 Deployment to Streamlit Cloud

1. Push to GitHub (ensure `.env` is gitignored)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repository
4. Set main file: `ui/app.py`
5. Add secrets in Streamlit Cloud dashboard:
   ```
   OPENAI_API_KEY = "sk-..."
   HF_TOKEN = "hf_..."
   ```
6. Deploy!

## 📊 Deployment to HuggingFace Spaces (Backup)

1. Create a new Space with Streamlit SDK
2. Upload all project files
3. Add secrets in Space settings
4. The app will auto-deploy

## 🎓 Fellowship Curriculum Alignment

| Fellowship Learning | MVP Implementation | Team |
|---|---|---|
| Multi-Agent Orchestration | 7-agent LangGraph pipeline | Team 3 |
| RAG Implementation | ChromaDB + Sentence Transformers | Team 2 |
| Human-in-the-Loop | 3 approval gates with Streamlit | Teams 2+3 |
| LLM-as-Judge | Automated RAG quality scoring | Team 4 |
| Guardrails & Safety | Input/output content filtering | Team 4 |
| Pydantic Data Modeling | 14 schema models | Team 1 |
| Prompt Engineering | Versioned prompts | All Teams |

---

**Voice-to-Agile MVP v2.1.0** | Built with ❤️ by Outskill Cohort 3
