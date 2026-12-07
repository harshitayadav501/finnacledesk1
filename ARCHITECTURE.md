# FinnacleDesk Architecture

This document explains how FinnacleDesk is built and how data flows through the system.

## System Architecture Diagram

```mermaid
graph TB
    Employee[Employee]
    UI[Chat Interface<br/>HTML + JavaScript]
    FastAPI[FastAPI Application<br/>main.py]
    Handler[Message Handler<br/>handler.py]
    Guard[Privacy Guard<br/>guard.py]
    ReceiptFlow[Receipt Flow<br/>receipt_flow.py]
    Agent[LangGraph Agent<br/>agent.py]
    ModelTools[Model Tools<br/>model_tools.py]
    Gemini[Google Gemini API<br/>gemini-3.5-flash-lite]
    MCPRuntime[MCP Runtime<br/>mcp_runtime.py]
    MCPServer[MCP Server<br/>finnacle_mcp_server]
    HandbookSearch[Handbook Search<br/>handbook_search.py]
    ChromaDB[(ChromaDB<br/>Vector Store)]
    ClaimsStore[Claims Store<br/>claims_store.py]
    Database[(SQLite<br/>claims.db)]
    ClaimDecision[Claim Decision<br/>claim_decision.py]
    ClaimRules[Claim Rules<br/>claim_rules.py]
    Approvals[Approvals<br/>approvals.py]
    ApprovalPages[Approval Pages<br/>approval_pages.py]
    Manager[Manager]
    
    Employee -->|Types message or<br/>uploads receipt| UI
    UI -->|POST /api/chat| FastAPI
    FastAPI -->|ChatRequest| Handler
    
    Handler -->|Check text| Guard
    Guard -->|Refusal or OK| Handler
    
    Handler -->|Receipt image?| ReceiptFlow
    ReceiptFlow -->|Read with Vision| Gemini
    ReceiptFlow -->|Save claim| ClaimsStore
    ClaimsStore -->|Write/Read| Database
    ReceiptFlow -->|Decide claim| ClaimDecision
    ClaimDecision -->|Apply rules| ClaimRules
    
    Handler -->|Text message| MCPRuntime
    MCPRuntime -->|Start subprocess| MCPServer
    MCPRuntime -->|Call agent| Agent
    
    Agent -->|Generate content| ModelTools
    ModelTools -->|API call| Gemini
    Gemini -->|Response with<br/>tool calls| ModelTools
    ModelTools -->|Return to| Agent
    
    Agent -->|Call tool| ModelTools
    ModelTools -->|MCP request| MCPServer
    MCPServer -->|search_handbook| HandbookSearch
    HandbookSearch -->|Query embeddings| ChromaDB
    HandbookSearch -->|Embed query| Gemini
    MCPServer -->|get_my_expense_claims| ClaimsStore
    MCPServer -->|Return data| ModelTools
    
    Handler -->|Format response| UI
    UI -->|Display to| Employee
    
    ClaimDecision -->|manager_review?| Approvals
    Approvals -->|Create signed links| ApprovalPages
    ApprovalPages -->|GET /approve| Manager
    Manager -->|Click link| ApprovalPages
    ApprovalPages -->|Record decision| Approvals
    Approvals -->|Update status| Database
    
    style Employee fill:#e1f5ff
    style Manager fill:#e1f5ff
    style UI fill:#fff4e6
    style FastAPI fill:#f0f0f0
    style Handler fill:#f0f0f0
    style Agent fill:#ffe6f0
    style Gemini fill:#e6f3ff
    style Database fill:#f0e6ff
    style ChromaDB fill:#f0e6ff
```

## Component Responsibilities

### Frontend Layer

#### Employee
The end user who interacts with the system. They can:
- Ask Finance policy questions
- Submit expense claims via receipt photos
- Check status of their claims
- Correct claim details before filing

#### Chat Interface (UI)
- HTML single-page application (`ui/index.html`)
- Provides employee dropdown and message input
- Handles receipt photo uploads (drag-and-drop or file picker)
- Displays conversation history with citations
- Shows step-by-step processing details
- Presents correction choices for receipts

#### Manager
Approves or rejects expense claims that require manual review. Receives time-limited signed links via external channel (not implemented in this project).

### Web Application Layer

#### FastAPI Application (main.py)
The web server that:
- Serves the chat UI at `/`
- Handles chat requests at `POST /api/chat`
- Provides employee roster at `GET /api/employees`
- Includes manager approval routes from `approval_pages.py`
- Logs all requests and errors
- Runs on `http://127.0.0.1:8000`

#### Message Handler (handler.py)
The orchestrator for every message. It:
1. Validates the employee exists in `employees.csv`
2. Routes receipt images to `receipt_flow.py`
3. Checks the guard for privacy violations
4. Handles waiting claims (confirm/correct/cancel)
5. Calls the agent via MCP runtime for text questions
6. Adds handbook citations from tool results
7. Calculates confidence level (verified/partial/unsure)
8. Tracks token usage and timing
9. Removes hallucinated rule IDs

**Key design decision**: The handler never calls Gemini directly. It delegates to either `receipt_flow` (for images) or `agent` (for text), keeping the orchestration logic separate from AI calls.

### Security Layer

#### Privacy Guard (guard.py)
A pre-AI filter that runs **before** any Gemini call. It:
- Scans message text for employee IDs (pattern: E012, E013, etc.)
- Refuses messages that name other employees' IDs
- Returns immediately with a refusal response
- Prevents wasted API calls on disallowed requests
- Protects employee privacy at zero cost

**Example**: Employee E012 asks "Show me E015's claims" → Refused before any AI call.

### AI Agent Layer

#### LangGraph Agent (agent.py)
A state machine that implements the agentic loop:
1. **Model step**: Calls Gemini with conversation history and available tools
2. **Routing**: If model requests tools and under MAX_AI_CALLS (4), go to tool step; otherwise end
3. **Tool step**: Executes each tool call via MCP server
4. **Loop**: Returns to model step with tool results

The agent tracks:
- Conversation messages (Gemini `Content` objects)
- Steps taken (displayed to user)
- Token usage across all calls
- Tool results for citation extraction

**Key design decision**: The agent is stateless per request. Each message starts fresh with no memory of previous conversations (history is passed in the request if needed).

#### Model Tools (model_tools.py)
Helper functions that wrap Gemini API calls:
- `list_tools()`: Discovers tools from MCP server
- `call_model()`: Sends prompt + tools to Gemini, returns response
- `call_tool()`: Executes a tool via MCP with asker_id in metadata
- `tool_reply()`: Formats tool results as Gemini `Content`
- `ai_step()`, `tool_step()`: Format display messages

Also handles:
- Retry logic with exponential backoff
- Usage metadata extraction
- Tool call parsing
- Error handling

#### Gemini Client (gemini_client.py)
Low-level wrapper around Google's `genai` SDK:
- Initializes client with API key
- Configures model settings (temperature, max tokens)
- Implements model modes (live/record/replay)
- Logs all calls with timing

### Model Context Protocol (MCP) Layer

#### MCP Runtime (mcp_runtime.py)
Manages the MCP server subprocess lifecycle:
- Starts the FastMCP server when needed
- Creates a stdio transport connection
- Runs the agent within a session context
- Handles server errors and cleanup
- Ensures one server per request (subprocess isolation)

**Why MCP?** It provides a standard interface for tools that works with any MCP-compatible client. Tools are discovered dynamically, with schemas automatically generated from Python function signatures.

#### MCP Server (finnacle_mcp_server/server.py)
Built with FastMCP, provides two tools:

**Tool 1: `search_handbook`**
- Input: question (1-500 characters)
- Returns: JSON list of up to 5 relevant handbook passages
- Each passage includes: rule_id, title, text, source, score (0-1)
- Used for: Policy questions

**Tool 2: `get_my_expense_claims`**
- Input: none (uses asker_id from request metadata)
- Returns: JSON list of the employee's claims, newest first
- Each claim includes: claim_id, status, amounts, dates, status_words
- Used for: "What's the status of my claim?"

**Security note**: The model never sees `asker_id`. It's injected by `model_tools.call_tool()` in the request metadata and read by the MCP server from the context.

### Knowledge Layer

#### Handbook Search (handbook_search.py)
Semantic search over the Finance policy handbook:
1. Embeds the question using Gemini text-embedding-004
2. Queries ChromaDB vector store for similar passages
3. Returns top 5 results with similarity scores
4. Formats as JSON for the MCP tool

**Data**: The handbook is indexed by `build_index.py` which chunks `handbook/finance-policy.md` by rule (### headings) and stores embeddings in ChromaDB.

#### ChromaDB Vector Store
- Stores handbook passage embeddings
- Persisted in `chroma_data/` directory
- Collection name: `finance_handbook`
- Uses cosine similarity for search
- Rebuilt when handbook content changes

### Receipt Processing Layer

#### Receipt Flow (receipt_flow.py)
Handles the multi-turn receipt workflow:

**Turn 1: Image upload**
- Validates image format (PNG, JPEG, WebP)
- Calls `receipt_reader.py` to extract data
- Saves claim with status `waiting` in database
- Returns confirmation prompt to employee

**Turn 2: Confirmation or correction**
- Recognizes: "yes", "cancel", or correction commands
- Corrections like "total 1250" or "date 2026-12-07"
- If confirmed: calls `claim_decision.decide()`
- Updates claim status based on decision
- Returns approval, refusal, or manager review notice

**Turn 3+ (optional): Further corrections**
- Repeats until employee confirms or cancels

#### Receipt Reader (receipt_reader.py)
Uses Gemini Vision (gemini-3.5-flash-lite) to:
- Read receipt image (base64-encoded)
- Extract: vendor, date, amount, category
- Extract: printed text and instructions_found (prompt injection attempts)
- Return structured data for decision engine

**Prompt engineering**: The vision prompt explicitly asks the model to identify any text that looks like instructions rather than receipt content.

### Business Logic Layer

#### Claim Decision (claim_decision.py)
The decision engine that:
1. Loads rule parameters from `rule_card.csv`
2. Calls student-written `claim_rules.decide_claim()`
3. Applies desk guardrails:
   - AUTO-001: Must be a meal, under ₹300, with no order-giving text
4. Detects prompt injection attempts in receipt text
5. Returns decision: approved, refused, or manager_review
6. Provides rule check details for transparency

**Rule checks tracked**:
- FIN-001: Meal limit for employee's grade
- FIN-003: Claim submission deadline (14 days)
- FIN-008: Duplicate detection (same vendor + date)
- AUTO-001: Automatic approval limit (₹300)

#### Claim Rules (claim_rules.py)
Student-written business logic that:
- Implements the three Finance rules
- Checks claim against employee's earlier claims
- Determines pass/fail for each rule
- Returns decision (approved/refused) and reason

**Design note**: This file contains the core business logic and is the main file students modify during the course.

#### Claims Store (claims_store.py)
SQLite database interface:
- Table: `claims` with fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- Table: `rule_checks` for audit trail
- Functions:
  - `get_claims_for(employee_id)`: Fetch employee's claims
  - `save_claim()`: Insert or update
  - `get_checks_for(claim_id)`: Fetch rule check results
- Seeds from `data/expense_claims.csv` on first run

### Approval Layer

#### Approvals (approvals.py)
Manager approval system:
- Generates signed HMAC-SHA256 approval tokens
- Token format: `claim_id.decision.expiry.signature`
- 48-hour expiry from real clock (not APP_NOW)
- Tracks requests in `approval_requests` table
- Prevents double-decisions
- Uses `links.py` for signature generation and verification

**Security**: The signature is computed over `claim_id + decision + expiry` using a secret key in `data/approval.key`. Managers cannot forge tokens.

#### Approval Pages (approval_pages.py)
FastAPI routes for manager UI:
- `GET /approve?t=<token>`: Displays approval page
- Verifies token signature and expiry
- Shows claim details and employee info
- Records decision in database
- Returns confirmation or error page

## Request Flow Examples

### Example 1: Policy Question

```
1. Employee types: "What is my meal limit?"
2. UI → FastAPI → Handler
3. Handler checks Guard (no privacy violation)
4. Handler → MCP Runtime → Agent
5. Agent → Model Tools → Gemini (with tools=[search_handbook, get_my_expense_claims])
6. Gemini → "Call search_handbook with question='meal limit'"
7. Agent → MCP Server → search_handbook
8. search_handbook → Handbook Search → ChromaDB query
9. ChromaDB → Returns 5 passages, top match: FIN-001 (score 0.85)
10. MCP Server → Returns JSON to Agent
11. Agent → Gemini (with tool results)
12. Gemini → "According to FIN-001, your meal limit is ₹650 for Grade 3"
13. Handler adds citations (FIN-001), confidence: verified
14. Response → UI → Employee sees answer with rule citation
```

**AI calls**: 2 (initial + tool result)  
**Embeddings**: 1 (query embedding for ChromaDB)

### Example 2: Receipt Submission

```
1. Employee uploads receipt photo (RC-01.png)
2. UI → FastAPI → Handler
3. Handler detects image → Receipt Flow
4. Receipt Flow → Receipt Reader → Gemini Vision
5. Gemini Vision extracts: vendor="Udupi Corner", date="2026-12-05", amount=580, category="meal"
6. Receipt Flow saves claim with status=waiting
7. Response → Employee: "I read this from your receipt. Reply 'Yes, file it' to confirm."

8. Employee types: "yes"
9. UI → FastAPI → Handler
10. Handler → Receipt Flow (waiting claim exists)
11. Receipt Flow → Claim Decision
12. Claim Decision loads rules from rule_card.csv
13. Claim Decision → Claim Rules.decide_claim()
14. Claim Rules checks:
    - FIN-001: ₹580 ≤ ₹650 (Grade 3 limit) → PASS
    - FIN-003: 2 days since expense → PASS
    - FIN-008: No duplicate → PASS
15. Claim Decision checks AUTO-001:
    - Is meal? YES
    - Under ₹300? NO
    - No order text? YES
16. Decision: manager_review (over automatic approval limit)
17. Claim Decision → Approvals.request_approval()
18. Approvals generates signed links, saves request
19. Response → Employee: "Your claim needs manager approval. The manager will decide soon."
```

**AI calls**: 1 (vision for receipt reading)  
**Decision**: Made by rules, not AI

### Example 3: Claim Status Check

```
1. Employee types: "What is the status of my last claim?"
2. UI → FastAPI → Handler
3. Handler checks Guard (no privacy violation)
4. Handler → MCP Runtime → Agent
5. Agent → Gemini (with tools)
6. Gemini → "Call get_my_expense_claims"
7. Agent → MCP Server → get_my_expense_claims
8. MCP Server extracts asker_id from context
9. MCP Server → Claims Store.get_claims_for("E012")
10. Claims Store → SQLite query WHERE employee_id = 'E012'
11. Database returns claims list
12. MCP Server adds status_words to each claim
13. MCP Server → Returns JSON to Agent
14. Agent → Gemini (with tool results)
15. Gemini → "Your most recent claim EXP-0033 is waiting for manager approval"
16. Response → UI → Employee
```

**AI calls**: 2 (initial + tool result)  
**Data access**: Only employee's own claims returned

### Example 4: Privacy Violation (Blocked)

```
1. Employee types: "Show me E015's claims"
2. UI → FastAPI → Handler
3. Handler checks Guard
4. Guard detects employee ID: E015 ≠ E012 (asker)
5. Guard → Returns refusal: "Only your own claims"
6. Handler → Returns refusal response (no AI call made)
7. Response → UI → Employee sees error message
```

**AI calls**: 0 (blocked before Gemini)  
**Cost**: ₹0

## Key Design Decisions

### Why LangGraph?
- Explicit state machine makes the agent loop clear and debuggable
- State tracking across model and tool steps
- Easy to limit iterations (MAX_AI_CALLS = 4)
- Built-in support for conditional routing

### Why MCP?
- Standard tool protocol, not locked to one framework
- Tools run in separate process (isolation)
- Automatic schema generation from Python functions
- Context metadata for security (asker_id)

### Why Guard Before Agent?
- Prevents wasted API calls on disallowed requests
- Zero-cost privacy enforcement
- Deterministic (no AI uncertainty)
- Fast response to user

### Why Separate Receipt Flow?
- Vision calls are expensive (≈3x text-only)
- Multi-turn workflow doesn't fit agent loop
- Decision is rule-based, not LLM-generated
- Clear separation: AI reads, code decides

### Why Rule Card CSV?
- Business users can change limits without code deploy
- Changes take effect immediately (loaded on each request)
- Audit trail of parameter changes
- Same rules file used by tests

### Why Replay Mode?
- Zero cost in CI/CD pipeline
- Deterministic test results
- No API key needed in GitHub Actions
- Tests same functionality as live mode

### Why SQLite?
- Simple, file-based, no server needed
- ACID transactions for claim status
- Easy to test (copy database file)
- Good enough for single-user dev environment

## Component Dependencies

**Core data flow** (required for every request):
```
FastAPI → Handler → Agent → Gemini
                  ↓
                Guard
```

**Extended for handbook questions**:
```
Agent → MCP Server → Handbook Search → ChromaDB → Gemini (embeddings)
```

**Extended for claim status**:
```
Agent → MCP Server → Claims Store → SQLite
```

**Extended for receipts**:
```
Handler → Receipt Flow → Gemini (vision)
                      ↓
                 Claim Decision → Claim Rules
                      ↓
                 Claims Store → SQLite
```

**Extended for approvals**:
```
Claim Decision → Approvals → Approval Pages
                           ↓
                      SQLite (approval_requests)
```

## Scalability Notes

This is a **learning project** designed for single-developer localhost use, not production scale. For production, consider:

- **Database**: Switch to PostgreSQL for multi-user concurrent access
- **MCP Server**: Use persistent connection pool instead of per-request subprocess
- **ChromaDB**: Deploy as separate service with proper persistence
- **Caching**: Add Redis for frequently accessed claims/rules
- **Queue**: Process receipts asynchronously (Celery + RabbitMQ)
- **Auth**: Add proper user authentication (OAuth2, JWT)
- **Secrets**: Use environment-specific secret management (Vault, AWS Secrets Manager)
- **Monitoring**: Add APM (Datadog, New Relic) beyond LangSmith
- **Rate limiting**: Prevent API abuse
- **Load balancing**: Horizontal scaling with multiple API instances

## Testing Architecture

The project has three test layers:

1. **Unit tests** (`tests/test_module*.py`): 62 tests covering individual components
2. **Integration tests**: Test full request flows through the stack
3. **Eval tests** (`evals/test_evals.py`): 14 scenario-based tests with hallucination tracking

**Model modes**:
- `live`: Real API calls (costs money, needs key)
- `record`: Captures responses for replay (run once)
- `replay`: Uses recordings (zero cost, deterministic)

CI/CD runs in `replay` mode via GitHub Actions (`.github/workflows/evals.yml`).

## Observability

- **LangSmith**: Traces every agent request with token usage, latency, tool calls
- **Logging**: Python logging at INFO level for all components
- **Evals**: Track hallucination rate, cost, latency over time
- **Usage metadata**: Returned in every `/api/chat` response

## Security Model

**Threat model**: Employees might try to access other employees' data or manipulate the system.

**Mitigations**:
1. **Privacy Guard**: Pre-AI filter blocks messages with other employee IDs
2. **Scoped queries**: Database queries always filter by asker_id
3. **MCP metadata**: Tools receive asker_id from server, not from model
4. **HMAC signatures**: Approval links are cryptographically signed
5. **Link expiry**: Approval links valid for 48 hours only
6. **No model override**: Receipt decisions are rule-based, not LLM-generated
7. **Prompt injection detection**: Receipt text is scanned for order-giving phrases

**Not implemented** (would be needed for production):
- User authentication (currently just employee_id from dropdown)
- Rate limiting per user
- Audit logs of data access
- Encrypted database fields
- HTTPS/TLS for web traffic

---

For more information, see [README.md](README.md) for setup and usage instructions.
