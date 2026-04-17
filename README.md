# 🏦 CXBot — AI Digital Banking Assistant

CXBot is a proof-of-concept AI assistant designed to enhance customer experience in digital banking through real-time query handling, intelligent recommendations, and contextual decision support.

---

## ✨ Features

- **FAQ Search** — Answers common banking questions from a curated knowledge base
- **Account Lookup** — Retrieves balances, account details, and recent transactions (demo data)
- **Product Recommendations** — Suggests banking products based on customer needs
- **Conversational Memory** — Maintains chat history within a session
- **Streamlit Chat UI** — Modern, interactive chat interface

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | OpenAI (`gpt-4o-mini` / configurable via `.env`) |
| Orchestration | LangChain Agents + Tools |
| Backend API | Flask + Flask-CORS |
| Frontend | Streamlit |
| Data | Mock JSON knowledge base |
| Config | python-dotenv (`.env`) |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- An OpenAI API key

### 1. Clone the repo

```bash
git clone https://github.com/<your-org>/ai-llm-cxbot.git
cd ai-llm-cxbot
```

### 2. Install dependencies

```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

### 3. Configure environment

Create `backend/.env`:

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.3
FLASK_PORT=5001
```

### 4. Start the backend

```bash
cd backend
python app.py
```

Backend runs at **http://localhost:5001**

### 5. Start the frontend

```bash
cd frontend
streamlit run streamlit_app.py --server.port 8501 --server.headless true
```

UI opens at **http://localhost:8501**

---

## 💬 Example Prompts

| Prompt | Tool Used |
|--------|-----------|
| "How do I open a savings account?" | `search_faq` |
| "Show me my account balances" | `get_account_info` |
| "Recommend a credit card for travel" | `get_product_recommendations` |

---

## 📁 Project Structure

```
ai-llm-cxbot/
├── backend/
│   ├── app.py                  # Flask API server
│   ├── orchestrator.py         # LangChain agent setup
│   ├── requirements.txt
│   ├── .env                    # API keys & config (not committed)
│   ├── data/
│   │   └── knowledge_base.json # FAQs, products, mock customer data
│   └── tools/
│       ├── __init__.py
│       └── banking_tools.py    # LangChain tool definitions
├── frontend/
│   ├── streamlit_app.py        # Streamlit chat UI
│   └── requirements.txt
├── docs/
│   └── ARCHITECTURE.md         # Architecture deep-dive
├── README.md
└── .gitignore
```

---

## 👤 Author

**Muthu Selvam** — [muthucse7@gmail.com](mailto:muthucse7@gmail.com)
🌐 [muthuselvamfintech.com](http://muthuselvamfintech.com/)

---

## 📄 License

See [LICENSE](LICENSE).
