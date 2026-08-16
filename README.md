# 🌿 Mental Wellbeing Companion

A single-file Streamlit app that turns a short check-in about how you've been doing into a structured, readable support plan — written in three passes by three differently-briefed AI specialists.

It is a reflection tool. It is not therapy, not a diagnosis, and not a replacement for a clinician.

---

## What it actually does

You fill in a short intake form: how things have been, how you're sleeping, your stress level, what you've been noticing, who you can lean on, and what you want out of it. The app then runs three sequential calls to the OpenAI API, each with its own system prompt and each able to read what the previous ones wrote:

| Stage | Section | Job |
|---|---|---|
| One | **Understanding** | Reflects your situation back, names the patterns across sleep / stress / symptoms / recent events, and flags what's worth a professional's eyes. |
| Two | **This week** | Evidence-based coping strategies, a realistic shape for a day, routes to real-world help, and one smallest-possible step for zero-capacity days. |
| Three | **The longer arc** | A four-to-twelve week arc, a lightweight way to track it, early-warning signs, and a plan for setbacks. |

Each section streams in as it's written, and the whole plan downloads as a markdown file.

### Features

- **Three-stage pipeline** — later stages see earlier output, so sections build instead of repeating
- **Live streaming** with a progress rail that fills in as each specialist finishes
- **Crisis detection** — if the intake text suggests someone may be unsafe, generation stops and helplines are shown instead
- **Region-aware helplines** — India (Tele-MANAS), US/Canada, UK/Ireland, plus a global directory
- **Persistent results** — the plan survives Streamlit reruns instead of vanishing on the next click
- **Markdown export**
- **Real error handling** — bad key, rate limit, no connection and API errors each say something useful
- **No data storage** — the API key lives in session memory only; nothing is written to disk or logged

---

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| UI | [Streamlit](https://streamlit.io) ≥ 1.30 | Pure-Python UI, no frontend build step |
| LLM | OpenAI Chat Completions via the official [`openai`](https://pypi.org/project/openai/) SDK ≥ 1.0 | Streaming, typed errors, no orchestration framework to break |
| Orchestration | Hand-rolled sequential pipeline | ~30 lines; replaced AutoGen's `SwarmAgent` API, which no longer exists in current releases |
| Styling | Custom CSS injected via `st.markdown` | Newsreader + Inter from Google Fonts, sage/off-white palette |
| Language | Python 3.9+ | `from __future__ import annotations` keeps the type hints 3.9-safe |

**No database, no backend, no build tooling.** One file, two dependencies.

---

## Setup

### 1. Requirements

- Python 3.9 or newer
- An OpenAI API key with credit on it — get one at [platform.openai.com/api-keys](https://platform.openai.com/api-keys)

### 2. Install

```bash
# clone or download the file, then:
cd mental-wellbeing-companion

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install streamlit openai
```

Or with a requirements file:

```txt
# requirements.txt
streamlit>=1.30
openai>=1.0
```

```bash
pip install -r requirements.txt
```

### 3. Run

```bash
streamlit run ai_mental_wellbeing_agent.py
```

It opens at `http://localhost:8501`.

### 4. Use it

1. Paste your API key into the sidebar (it's a password field — never stored, never logged)
2. Pick a model — `gpt-4o` is the default; `gpt-4o-mini` is roughly 15× cheaper and still good here
3. Fill in the form and press **Write my plan**
4. Read the three tabs, download the markdown if you want to keep it

---

## Configuration

Everything worth changing sits near the top of the file:

| Constant | What it controls |
|---|---|
| `MODELS` | The model dropdown options |
| `SYMPTOMS`, `SUPPORTS` | The multiselect choices in the form |
| `CRISIS_PATTERNS` | Regex list that triggers the safety stop |
| `HELPLINE_HTML` | Which helplines are shown — **edit this for your region** |
| `SHARED_RULES` | Guardrails appended to all three system prompts |
| `AGENTS` | The three specialists: label, heading, and full system prompt |
| `THEME_CSS` | Colours, fonts, spacing |

Temperature (`0.6`) and `max_tokens` (`1100`) are set in `stream_stage()`.

### Using an API key from the environment

If you'd rather not paste the key each time, replace the sidebar input:

```python
import os
api_key = os.getenv("OPENAI_API_KEY", "")
```

…and export it before launching:

```bash
export OPENAI_API_KEY="sk-..."   # Windows: set OPENAI_API_KEY=sk-...
```

---

## How the pipeline works

```
intake form
    │
    ▼
build_profile()  ──▶  a plain-text summary of everything you entered
    │
    ├─▶ stage 1  Understanding   (profile)
    │        │
    ├─▶ stage 2  This week       (profile + stage 1 output)
    │        │
    └─▶ stage 3  The longer arc  (profile + stages 1 & 2 output)
             │
             ▼
      session_state.output  ──▶  tabs + markdown download
```

Prior sections are truncated to 2,500 characters each when passed forward, which keeps context predictable and cost flat regardless of how long a section runs.

**Cost per plan:** roughly 3,000–5,000 output tokens across three calls. On `gpt-4o` that's a few cents; on `gpt-4o-mini`, a fraction of one.

---

## Safety design

This is a mental health tool, so a few things are deliberate rather than incidental:

- **The crisis stop is not a warning banner — it halts generation.** If the intake text matches `CRISIS_PATTERNS`, the app shows helplines and does not produce a plan. Handing someone a twelve-week wellness arc when they've written that they want to die is the wrong response.
- **`SHARED_RULES` is appended to every system prompt** and forbids: naming a disorder as fact, suggesting pain or cold shock or restriction as coping tools, and giving calorie, weight, fasting or intense-exercise targets.
- **Helplines are listed by region.** The original version of this app listed only US numbers, which are useless to most of the world.
- Regex matching is a blunt instrument. It will miss indirect phrasing and occasionally fire on a song lyric. Treat it as a floor, not a filter.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: openai` | `pip install openai` — check your venv is active |
| "That API key was rejected" | Key is wrong, revoked, or has a stray space. Regenerate it. |
| "The API is rate-limited or the account is out of credit" | Check billing at platform.openai.com; free-tier keys have no credit |
| "Couldn't reach the API" | Network, VPN, or firewall blocking `api.openai.com` |
| API error 404 on a model | Your account doesn't have access to it — try `gpt-4o-mini` |
| Fonts look wrong | Google Fonts is blocked; it falls back to system serif/sans, which is fine |
| Styling looks off after a Streamlit upgrade | Streamlit changes internal DOM classes; the `data-testid` selectors in `THEME_CSS` may need updating |

---

## Limitations

- Single-turn: it reads the form once and writes. There's no follow-up conversation.
- No memory between sessions. Close the tab and the plan is gone unless you downloaded it.
- English-only prompts. The models will answer in other languages if you write in them, but the guardrail text stays English.
- The model can be confidently wrong about you. It has one form's worth of context and no history.

---

## If you're the one using it

Take what fits and leave what doesn't. If a section feels off, that mismatch is itself useful information to bring to a real clinician.

**If you're in crisis, skip the app:**
- **India** — Tele-MANAS **14416** (24/7, free, multilingual) · AASRA 9820466726
- **US & Canada** — call or text **988**
- **UK & Ireland** — Samaritans **116 123**
- **Anywhere** — [findahelpline.com](https://findahelpline.com)
- Immediate danger: contact local emergency services.
