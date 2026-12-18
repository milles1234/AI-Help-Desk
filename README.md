# HR/IT Helpdesk Agent (LangGraph)

A voice-enabled AI helpdesk agent that answers employee HR and IT questions using **RAG over policy documents**, **live employee data through an MCP server connected to Postgres**, and a **layered guardrail system** applied identically to typed and spoken input.

See [project-descption.md](project-descption.md) for the full architecture and design specification.

## Repository Structure

```
helpdesk/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── .env.example
├── README.md
├── app/
│   ├── main.py                # FastAPI: /health, /chat, /voice
│   ├── config.py              # Environment settings
│   ├── graph.py               # LangGraph definition (state, nodes, edges)
│   ├── state.py               # HelpdeskState
│   ├── guardrails/
│   │   ├── injection.py       # Prompt-injection detection
│   │   ├── scope.py           # HR/IT scope classification
│   │   └── pii.py             # PII redaction & source verification
│   ├── rag/
│   │   ├── ingest.py          # Policy chunking + pgvector ingestion
│   │   └── retriever.py       # search_policies tool & similarity threshold
│   ├── voice/
│   │   ├── stt.py             # Speech-to-text + spoken employee ID normalization
│   │   └── tts.py             # Text-to-speech (redacted output only)
│   └── tools/
│       └── ticket.py          # create_ticket tool
├── mcp_server/
│   └── server.py              # FastMCP Postgres tools (read-only role)
├── db/
│   ├── schema.sql             # Tables, pgvector extension, readonly role
│   └── seed.sql               # Sample employees, leave balances, assets, tickets
├── data/policies/*.md         # HR and IT policy documents
├── tests/
│   ├── test_questions.py      # 10-question test plan + PII/voice checks
│   └── results.md             # Test run results template
└── ui/
    └── index.html             # Web UI with text chat and push-to-talk mic
```

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
# Add your API keys (LLM_API_KEY, OPENAI_API_KEY, etc.)
```

### 2. Local Python development (with `uv`)

```bash
uv sync --extra dev
```

### 3. Start everything with Docker

```bash
docker compose up --build
```

Services:
- **Postgres + pgvector**: `localhost:5432`
- **MCP Server (FastMCP)**: `http://localhost:8001`
- **FastAPI Backend**: `http://localhost:8000` (`/docs` for Swagger UI)
- **Web UI**: `http://localhost:8501`

### 4. Ingest policy documents

```bash
docker compose exec app python -m app.rag.ingest
```

### 5. Run the test suite

```bash
docker compose exec app python tests/test_questions.py
```
