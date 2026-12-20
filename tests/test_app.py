"""Tests for the pure helpers in app.py — no API key, no network.

app.py is a Streamlit app, so importing it needs a stubbed `streamlit`
module plus stubs for the optional heavy imports (python-dotenv,
langchain-groq, tavily). Only the standard library is needed to run
these tests. Run from the repo root:

    python -m pytest

NOTE: importing app.py calls init_db(), which creates history.db in the
current directory (it is gitignored). That is the app's normal startup
behaviour, not something these tests do.
"""

import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class _Ctx:
    """Minimal context manager standing in for a Streamlit container."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _SessionState(dict):
    """dict that also allows attribute access, like st.session_state."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name)

    def __setattr__(self, name, value):
        self[name] = value


class _FakeStreamlit(types.ModuleType):
    """Only the Streamlit calls app.py makes at import time."""

    def __init__(self):
        super().__init__("streamlit")
        self.session_state = _SessionState()
        self.sidebar = _Ctx()
        self.secrets = {}

    def set_page_config(self, *args, **kwargs):
        return None

    def markdown(self, *args, **kwargs):
        return None

    def error(self, *args, **kwargs):
        return None

    def warning(self, *args, **kwargs):
        return None

    def success(self, *args, **kwargs):
        return None

    def info(self, *args, **kwargs):
        return None

    def caption(self, *args, **kwargs):
        return None

    def write(self, *args, **kwargs):
        return None

    def title(self, *args, **kwargs):
        return None

    def subheader(self, *args, **kwargs):
        return None

    def text_area(self, *args, **kwargs):
        return ""

    def text_input(self, *args, **kwargs):
        return ""

    def button(self, *args, **kwargs):
        return False

    def selectbox(self, label, options, index=0, **kwargs):
        return options[index]

    def slider(self, label, min_value=None, max_value=None, value=None, step=None, **kwargs):
        return value

    def radio(self, label, options, index=0, **kwargs):
        return options[index]

    def columns(self, spec, **kwargs):
        count = spec if isinstance(spec, int) else len(spec)
        return [_Ctx() for _ in range(count)]

    def tabs(self, labels, **kwargs):
        return [_Ctx() for _ in labels]

    def spinner(self, *args, **kwargs):
        return _Ctx()

    def chat_input(self, *args, **kwargs):
        return ""

    def download_button(self, *args, **kwargs):
        return False

    def rerun(self, *args, **kwargs):
        return None

    def cache_resource(self, *args, **kwargs):
        def decorator(func):
            return func

        return decorator

    def stop(self, *args, **kwargs):
        return None


def _install_stubs():
    sys.modules["streamlit"] = _FakeStreamlit()
    dotenv = types.ModuleType("dotenv")
    dotenv.load_dotenv = lambda *args, **kwargs: None
    sys.modules["dotenv"] = dotenv
    langchain_groq = types.ModuleType("langchain_groq")
    langchain_groq.ChatGroq = MagicMock
    sys.modules["langchain_groq"] = langchain_groq
    tavily = types.ModuleType("tavily")
    tavily.TavilyClient = MagicMock
    sys.modules["tavily"] = tavily


_install_stubs()

import app  # noqa: E402 — import after the stubs above


SAMPLE_REPORT = """### 🎯 Verdict Summary
- **Veracity Score:** [82]%
- **Final Verdict:** MOSTLY TRUE

### 📊 Step-by-Step Analysis
- The claim matches official records.
"""


def test_extract_verdict_summary_returns_summary_block():
    summary = app.extract_verdict_summary(SAMPLE_REPORT)
    assert "Veracity Score" in summary
    assert "MOSTLY TRUE" in summary
    assert "Step-by-Step" not in summary


def test_extract_verdict_summary_missing_section_returns_empty():
    assert app.extract_verdict_summary("no verdict here") == ""


def test_extract_veracity_score_parses_bracketed_percent():
    assert app.extract_veracity_score(SAMPLE_REPORT) == 82


def test_extract_veracity_score_clamps_above_100():
    assert app.extract_veracity_score("Veracity Score: 150%") == 100


def test_extract_veracity_score_missing_returns_zero():
    assert app.extract_veracity_score("no score here") == 0


def test_safe_html_escapes_script_and_event_handlers():
    nasty = '<img src=x onerror=alert(1)> & <script>alert(2)</script>'
    escaped = app.safe_html(nasty)
    assert "<img" not in escaped
    assert "<script" not in escaped
    assert "onerror=" in escaped  # the text survives, the tag does not
    assert "&lt;img" in escaped


def test_safe_html_turns_newlines_into_breaks():
    assert app.safe_html("one\ntwo") == "one<br>two"


def test_model_options_have_no_retired_llama_models():
    assert "llama-3.3-70b-versatile" not in app.MODEL_OPTIONS
    assert "llama3-70b-8192" not in app.MODEL_OPTIONS
    assert app.MODEL_OPTIONS == ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]


def test_fallback_model_is_the_other_gpt_oss_model():
    assert app.FALLBACK_MODEL["openai/gpt-oss-120b"] == "openai/gpt-oss-20b"
    assert app.FALLBACK_MODEL["openai/gpt-oss-20b"] == "openai/gpt-oss-120b"


def test_extract_veracity_score_parses_bold_markers_around_number():
    assert app.extract_veracity_score("Veracity Score: **82%**") == 82
    assert app.extract_veracity_score("**Veracity Score: 82%**") == 82


def test_extract_veracity_score_is_case_insensitive():
    assert app.extract_veracity_score("veracity score: [7]%") == 7
