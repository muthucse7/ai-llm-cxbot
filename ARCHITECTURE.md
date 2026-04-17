# 🏗 Architecture — CXBot

## High-Level Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit UI (8501)                   │
│              Chat interface + Sidebar prompts            │
└──────────────────────┬──────────────────────────────────┘
                       │  HTTP POST /api/chat
                       ▼
┌─────────────────────────────────────────────────────────┐
│                  Flask API Server (5001)                 │
│         Routes: / , /api/health , /api/chat             │
│         Session management (in-memory dict)             │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              LangChain Agent Orchestrator                │
│                                                         │
│  ┌───────────────────────────────────────────────────┐  │
│  │  ChatOpenAI LLM  (gpt-4o-mini / configurable)    │  │
│  └───────────────────────┬───────────────────────────┘  │
│                          │                              │
│    Agent decides which tool(s) to call based on input   │
│                          │                              │
│  ┌───────────┬───────────┴───────────┬──────────────┐  │
│  │search_faq │ get_account_info      │get_product_  │  │
│  │           │                       │recommendations│  │
│  └─────┬─────┴───────────┬───────────┴──────┬───────┘  │
│        └─────────────────┼──────────────────┘           │
└──────────────────────────┼──────────────────────────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │   knowledge_base.json   │
              │  FAQs · Products · Mock │
              │     Customer Data       │
              └─────────────────────────┘
```

---

## Component Details

### 1. Frontend — Streamlit (`frontend/streamlit_app.py`)

| Responsibility | Details |
|---------------|---------|
| Chat UI | `st.chat_input` / `st.chat_message` for conversational UX |
| Session state | Messages and session ID stored in `st.session_state` |
| Sidebar | Quick-start prompts, clear chat button |
| Backend calls | `requests.post()` to Flask `/api/chat` |

### 2. Backend API — Flask (`backend/app.py`)

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | API info & available endpoints |
| `/api/health` | GET | Health check, confirms agent is loaded |
| `/api/chat` | POST | Accepts `{message, session_id}`, returns `{reply}` |
| `/api/sessions/<id>` | DELETE | Clears a chat session |

- **Session store**: In-memory `dict[str, list]` of LangChain `HumanMessage` / `AIMessage` objects
- **CORS** enabled for cross-origin frontend access

### 3. Orchestrator — LangChain Agent (`backend/orchestrator.py`)

- Uses `create_openai_tools_agent` with a system prompt defining CXBot's persona
- Supports **chat history** via `MessagesPlaceholder`
- Wraps execution in `AgentExecutor` with `max_iterations=5`
- LLM configuration (model, temperature, base URL) loaded from `.env`

### 4. Tools (`backend/tools/banking_tools.py`)

| Tool | Input | Description |
|------|-------|-------------|
| `search_faq` | `query: str` | Keyword-scores FAQs and returns top 3 matches |
| `get_account_info` | `customer_id: str` | Returns mock account balances & recent transactions |
| `get_product_recommendations` | `need: str` | Matches products by keyword against features |

All tools read from the shared `knowledge_base.json` file.

### 5. Knowledge Base (`backend/data/knowledge_base.json`)

Contains three sections:

- **`faqs`** — Banking FAQ entries with `id`, `category`, `question`, `answer`
- **`products`** — Product catalog with features, APY/APR, fees
- **`mock_customer`** — Demo customer with accounts and transactions

---

## Data Flow — Chat Request

```
1. User types message in Streamlit UI
2. Streamlit sends POST /api/chat {message, session_id}
3. Flask retrieves chat_history for session
4. AgentExecutor.invoke({input, chat_history})
5. LLM decides tool(s) to call (or responds directly)
6. Tool reads knowledge_base.json, returns text
7. LLM synthesises final response
8. Flask appends to session history, returns {reply}
9. Streamlit displays reply in chat bubble
```

---

## Configuration (`.env`)

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI authentication | `sk-proj-...` |
| `OPENAI_API_BASE` | API base URL (OpenAI / Azure / proxy) | `https://api.openai.com/v1` |
| `OPENAI_MODEL` | Model identifier | `gpt-4o-mini` |
| `OPENAI_TEMPERATURE` | Response creativity (0.0–1.0) | `0.3` |
| `FLASK_PORT` | Backend server port | `5001` |

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| LangChain Tools Agent | Lets the LLM autonomously decide which tool to call |
| JSON knowledge base | Simple, no database needed for a PoC |
| In-memory sessions | Sufficient for demo; swap for Redis in production |
| Streamlit frontend | Rapid prototyping with built-in chat components |
| Flask backend | Lightweight API layer, decoupled from UI |
| Port 5001 | Avoids macOS AirPlay Receiver conflict on port 5000 |

---

## 👤 Author

**Muthu Selvam** — [muthucse7@gmail.com](mailto:muthucse7@gmail.com)
🌐 [muthuselvamfintech.com](http://muthuselvamfintech.com/)
