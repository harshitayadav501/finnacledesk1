# FinnacleDesk

An AI-powered Finance help desk built with FastAPI, Google Gemini, and LangGraph. FinnacleDesk helps employees with Finance policy questions and automates expense claim processing with intelligent receipt reading and rule-based decision making.

## What FinnacleDesk Does

FinnacleDesk is an employee service desk that:

- **Answers Finance policy questions** by searching the company handbook using semantic search (ChromaDB + Gemini embeddings)
- **Processes expense claims automatically** by reading receipt photos with Gemini Vision, extracting key details, and applying business rules
- **Protects employee privacy** with a guard that prevents access to other employees' data before any AI call
- **Routes claims to managers** when automatic approval isn't possible (over limits, duplicates, or suspicious content)
- **Provides secure approval workflows** with signed time-limited links for managers

## Main Features

### 1. Policy Question Answering
- Semantic search through the FinWorks Finance Policy handbook
- Returns relevant rule passages with confidence scores
- Cites sources (rule IDs) and shows verification level
- Handles off-topic questions gracefully

### 2. Expense Claim Processing
- Reads receipt photos (PNG, JPEG, WebP) using Gemini Vision
- Extracts: vendor, date, amount, category, and printed text
- Validates against business rules (limits, deadlines, duplicates)
- Detects prompt injection attempts in receipt text
- Automatic approval for qualifying claims under ₹300
- Manager review for claims over limits or with issues

### 3. Privacy & Security
- Pre-AI guard prevents employees from seeing others' claims
- Employee-scoped database queries (can only see own claims)
- MCP tools enforce asker_id context from request metadata
- Signed HMAC approval links with 48-hour expiry
- API keys stored in .env, never committed to git

### 4. Intelligent Agent
- LangGraph state machine with model and tool steps
- Two MCP tools: `search_handbook` and `get_my_expense_claims`
- Maximum 4 AI calls per request to prevent loops
- Tracks token usage and latency for each request

### 5. Automated Testing
- 14 eval cases covering all major scenarios
- Replay mode using pre-recorded Gemini responses (zero cost in CI)
- Tracks hallucination rate, cost, and latency
- Runs on every push to GitHub via GitHub Actions

## Technologies Used

- **FastAPI** - Web framework and REST API
- **Google Gemini 3.5 Flash-Lite** - LLM for understanding and vision for receipt reading
- **LangGraph** - Agent state machine and control flow
- **MCP (Model Context Protocol)** - Tool interface for AI model
- **ChromaDB** - Vector database for semantic handbook search
- **SQLite** - Expense claims and approval tracking
- **Pydantic** - Request validation and data models
- **LangSmith** - Tracing and observability
- **pytest** - Testing framework with 62 tests
- **uv** - Fast Python package manager

## Project Structure

```
FinnacleDesk/
├── main.py                    # FastAPI application, routes
├── handler.py                 # Message handler, orchestrates flow
├── agent.py                   # LangGraph agent (model + tool loop)
├── guard.py                   # Privacy guard (pre-AI refusal logic)
├── model_tools.py             # Gemini API helpers
├── gemini_client.py           # Low-level Gemini client
├── handbook_search.py         # ChromaDB semantic search
├── receipt_flow.py            # Receipt processing workflow
├── receipt_reader.py          # Gemini Vision receipt reading
├── claim_decision.py          # Business rule engine
├── claim_rules.py             # Student-written rule logic
├── claims_store.py            # SQLite claims database
├── approvals.py               # Manager approval system
├── approval_pages.py          # Manager approval UI routes
├── links.py                   # HMAC signature for approval links
├── mcp_runtime.py             # MCP server lifecycle management
├── model_mode.py              # Live/record/replay for testing
├── finnacle_mcp_server/
│   └── server.py              # MCP tools (FastMCP)
├── data/
│   ├── employees.csv          # Employee roster
│   ├── expense_claims.csv     # Seed data for claims
│   ├── rule_card.csv          # Business rule parameters
│   └── approval.key           # HMAC key (auto-generated)
├── handbook/
│   └── finance-policy.md      # Finance policy handbook
├── receipts/                  # Receipt images for testing
├── ui/
│   ├── index.html             # Chat interface
│   └── assets/                # CSS, JavaScript
├── tests/                     # 62 pytest tests
├── evals/
│   ├── scenarios.yaml         # 14 eval cases
│   ├── test_evals.py          # Eval runner
│   └── recordings/            # Pre-recorded Gemini responses
├── chroma_data/               # Vector DB storage
├── pyproject.toml             # Dependencies
└── .env                       # API keys (not in git)
```

## Setup Instructions

### Prerequisites

- **Python 3.12+** (the project uses Python 3.12 features)
- **uv** package manager - Install from [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/)
- **Google AI API key** (Gemini) - Get one free at [aistudio.google.com](https://aistudio.google.com/)
- **LangSmith account** (optional, for tracing) - Sign up at [smith.langchain.com](https://smith.langchain.com/)

### Installation Steps

1. **Clone the repository**
   ```powershell
   git clone <repository-url>
   cd FinnacleDesk
   ```

2. **Install dependencies**
   ```powershell
   uv sync
   ```
   This creates a virtual environment in `.venv` and installs all packages.

3. **Set up environment variables**
   
   Copy the example file:
   ```powershell
   Copy-Item .env.example .env
   ```
   
   Edit `.env` and add your keys:
   ```
   GEMINI_API_KEY=your_api_key_here
   LANGSMITH_API_KEY=your_langsmith_key_here
   LANGSMITH_TRACING=true
   LANGSMITH_PROJECT=finnacledesk
   ```

4. **Build the handbook search index**
   ```powershell
   uv run python build_index.py
   ```
   This creates the ChromaDB vector database in `chroma_data/`.

5. **Initialize the claims database**
   ```powershell
   uv run python claims_store.py
   ```
   This creates `data/claims.db` and seeds it with sample data.

## How to Run

### Start the web server

```powershell
uv run python main.py
```

The server starts on `http://127.0.0.1:8000`

Open your browser and navigate to that URL to access the chat interface.

### Test with the command-line tool

```powershell
uv run python ask.py E012 "What is my meal limit?"
```

Replace `E012` with any employee ID from `data/employees.csv`.

### Stop the server

Press `Ctrl+C` in the terminal.

## How to Run Tests

### Run all tests (62 tests)

```powershell
uv run pytest
```

### Run specific module tests

```powershell
uv run pytest tests/test_module6.py
```

### Run the eval suite (14 cases)

In replay mode (no API calls, uses recordings):
```powershell
$env:MODEL_MODE='replay'; uv run pytest evals
```

In live mode (makes real Gemini calls):
```powershell
$env:MODEL_MODE='live'; uv run pytest evals
```

### Run with coverage

```powershell
uv run pytest --cov
```

### Check system setup

```powershell
uv run python check.py
```

This verifies:
- Environment variables are set
- API routes respond correctly
- Gemini API connectivity
- Handbook index exists
- LangSmith tracing is configured

## Example Usage

### Ask a policy question

Employee: **"What is my meal limit?"**

FinnacleDesk searches the handbook, finds rule FIN-001, and replies with the limit for the employee's grade (₹650 for Grade 3).

### Check claim status

Employee: **"What is the status of my last claim?"**

FinnacleDesk calls the `get_my_expense_claims` MCP tool and returns the most recent claim with its current status.

### Submit a receipt

Employee attaches a receipt photo and confirms.

FinnacleDesk:
1. Reads the receipt with Gemini Vision
2. Extracts vendor, date, amount, category
3. Applies business rules (FIN-001, FIN-003, FIN-008)
4. Either approves automatically (under ₹300) or routes to manager

### Manager approval

Manager receives an email with Approve and Reject links. Clicking a link records the decision in the database and updates the claim status.

## Development Notes

- **Never commit .env** - API keys stay local
- **Use 127.0.0.1, not localhost** - Consistent across the codebase
- **Model mode** - Set `MODEL_MODE=replay` for tests, `live` for real API calls, `record` to capture new responses
- **Approval key** - Auto-generated in `data/approval.key` on first use
- **Windows compatibility** - All commands use PowerShell syntax

## Project Background

FinnacleDesk was built incrementally across six modules:

1. **Module 1**: FastAPI server, chat UI, employee roster
2. **Module 2**: Handbook search with ChromaDB and Gemini embeddings
3. **Module 3a**: MCP tools for handbook search and claims lookup
3. **Module 3b**: LangGraph agent with privacy guard
4. **Module 4**: Receipt reading and expense claim processing
5. **Module 5**: Manager approval workflow with signed links
6. **Module 6**: Automated evals with replay mode for CI/CD

Each module built on the previous one, following test-driven development practices.

## Troubleshooting

**"No module named 'chromadb'" or similar**
- Run `uv sync` to install dependencies

**"Handbook index not found"**
- Run `uv run python build_index.py`

**"GEMINI_API_KEY not found"**
- Check that `.env` exists and contains your API key

**"MCP server failed to start"**
- Check that `finnacle_mcp_server/server.py` exists
- The MCP server runs as a subprocess, logs appear in the console

**Tests fail in CI**
- Use `MODEL_MODE=replay` to avoid making live API calls
- Ensure recordings exist in `evals/recordings/`

## License

This is a learning project built as part of a software development course.

## Author

Built by Hrishi as part of the G.U.I.D.E. AI-SDP classroom program.
