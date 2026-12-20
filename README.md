# 🛡️ TruthGuard AI — Expert Content Verification Tool

An enterprise-grade, AI-powered fact-checking application designed to combat misinformation. TruthGuard AI utilizes **Tavily's Advanced Search API** to scour the web in real-time and **Groq's GPT-OSS models** to critically analyze claims, ensuring you always know what's fact and what's fiction.

---

## ✨ Core Features

* **Real-Time Fact Checking:** Paste any news, tweet, or claim, and let the AI instantly cross-reference it with live global web data.
* **Comprehensive Verdicts:** Receives a structured report including a Veracity Score (0-100%), Final Verdict (True/False/Misleading), and a Step-by-Step Logical Analysis.
* **Bias Detection:** Identifies clickbait tactics, emotional manipulation, and logical fallacies within the user's claim.
* **Transparent Sourcing:** View all URLs and content snippets the AI used to formulate its decision.
* **Interactive Interrogation (Chat):** Ask follow-up questions directly to the AI regarding the specific claim and evidence.
* **Premium UI/UX:** A responsive, glassmorphism-inspired dark theme built for readability and professional use.
* **Downloadable Reports:** Export full fact-check analyses in Markdown format for record-keeping.
* **Verification History:** Past verifications are saved in a local SQLite database and can be reloaded or deleted from the sidebar.

---

## 🛠️ Technology Stack

* **Frontend & Framework:** [Streamlit](https://streamlit.io/) (with Custom CSS)
* **Language Model:** [OpenAI GPT-OSS 120B](https://groq.com/) (via Groq + LangChain), with automatic fallback to GPT-OSS 20B
* **Search Engine:** [Tavily Advanced Search API](https://tavily.com/)
* **Inference Engine:** Groq LPU (for near-instant generation)
* **History Storage:** SQLite (`history_manager.py`)

---

## 🚀 Getting Started

### Prerequisites
1.  A free [Groq API Key](https://console.groq.com/keys)
2.  A free [Tavily API Key](https://app.tavily.com/)
3.  Python 3.9+

### Installation Steps

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Awaisranahmad/AI-Based-Content-Verification-Tool.git
    cd AI-Based-Content-Verification-Tool
    ```

2.  **Install necessary dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Environment Variables:**
    Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your keys (the real file is gitignored — never commit it):
    ```toml
    GROQ_API_KEY = "your_groq_api_key_here"
    TAVILY_API_KEY = "your_tavily_api_key_here"
    ```
    You can also put the same keys in a `.env` file, or type them in the sidebar when the app starts.

4.  **Launch the application:**
    ```bash
    streamlit run app.py
    ```

---

## ⚙️ Configuration (Sidebar Controls)

* **LLM Core:** Switch between `openai/gpt-oss-120b` (default) and `openai/gpt-oss-20b`. If the selected model is ever retired, the app automatically retries once with the other one.
* **Strictness (Temperature):** Adjust how "creative" the AI is. Lower values (default: 0.1) force strict factual adherence.
* **Search Depth:** Toggle between `basic` (faster) and `advanced` (more comprehensive) Tavily searches.
* **Max Sources:** Control how many distinct web sources the AI analyzes per query.

---

## 🧪 Tests

Run the suite from the repo root (no API key or network needed):

```bash
python -m pytest
```

* `tests/test_history_manager.py` — SQLite history: create, save, list, delete.
* `tests/test_app.py` — verdict/score parsing (including the 0–100 clamp), HTML escaping for chat messages, and the model/fallback configuration.

---

## 🔒 Security

* Chat messages and AI replies are HTML-escaped before rendering, so a `<img onerror=...>` in a message cannot run as live HTML (stored XSS).
* API keys are read from the environment, `.env`, or `.streamlit/secrets.toml` — `secrets.toml` is gitignored, and `.streamlit/secrets.toml.example` shows the format with placeholder values only.
* History is stored locally in SQLite with parameterized queries.

---

## 📋 Changelog

* **2026-12-20** — Fixed veracity score parsing: the report format the app asks for is `**Veracity Score:** [82]%`, but the score regex did not allow the bold markers between the colon and the number, so every verification was saved to history with a score of 0 (the existing bracketed-percent test covered exactly this format and would have failed — the suite had not been run when it was added). The regex now allows bold markers around the number and matches case-insensitively, and two tests cover the bold-number and lowercase variants (14 tests total).

* **2026-11-29** — Fixed retired Groq models: the app offered only `llama-3.3-70b-versatile` and `llama3-70b-8192`, both retired by Groq for free/developer-tier accounts on 2026-08-16, so every verification failed with a 404. The model choices are now Groq's recommended replacements `openai/gpt-oss-120b` (default) and `openai/gpt-oss-20b`, with a one-time automatic fallback to the other model if the selected one is retired. Also: chat messages are now HTML-escaped (stored-XSS fix), veracity scores are clamped to 0–100, missing `secrets.toml` no longer crashes startup, `.streamlit/secrets.toml` is gitignored with an example file, and `tests/test_app.py` covers the new behaviour. README clone URL corrected to the real repository.

---

## ⚖️ Disclaimer
TruthGuard AI is a powerful assistant, but AI models can hallucinate or misinterpret critical data. Always cross-reference critical claims with official, trusted news outlets.
