"""
Mental Wellbeing Companion
--------------------------
A three-specialist support planner built on Streamlit + the OpenAI API.

Run with:
    pip install streamlit openai
    streamlit run ai_mental_wellbeing_agent.py

This tool is educational and supportive. It is not therapy, not a diagnosis,
and not a substitute for a licensed clinician.
"""

from __future__ import annotations

import re
from datetime import datetime

import streamlit as st

try:
    from openai import OpenAI
    from openai import (
        APIConnectionError,
        APIStatusError,
        AuthenticationError,
        RateLimitError,
    )
except ImportError:  # pragma: no cover
    st.error("The `openai` package is missing. Install it with:  pip install openai")
    st.stop()


# --------------------------------------------------------------------------- #
# Page setup
# --------------------------------------------------------------------------- #

st.set_page_config(
    page_title="Mental Wellbeing Companion",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="expanded",
)


THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&family=Inter:wght@400;500;600&display=swap');

:root {
    --ink:      #16262B;
    --ink-soft: #4A5C60;
    --paper:    #F6F8F5;
    --card:     #FFFFFF;
    --line:     #E1E7E1;
    --sage:     #5F8C74;
    --sage-dim: #EAF1EC;
    --rust:     #A2543F;
}

html, body, [class*="css"], .stApp {
    background-color: var(--paper);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--ink);
}

/* Trim Streamlit's default top padding */
.block-container { padding-top: 2.4rem; padding-bottom: 4rem; max-width: 820px; }
#MainMenu, footer { visibility: hidden; }

h1, h2, h3 { font-family: 'Newsreader', Georgia, serif; font-weight: 500; letter-spacing: -0.01em; }
h1 { font-size: 2.6rem; line-height: 1.1; margin-bottom: .2rem; }

/* --- masthead ---------------------------------------------------------- */
.masthead { border-bottom: 1px solid var(--line); padding-bottom: 1.4rem; margin-bottom: 1.8rem; }
.masthead .eyebrow {
    font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
    color: var(--sage); font-weight: 600; margin-bottom: .5rem;
}
.masthead p.lede { color: var(--ink-soft); font-size: 1.02rem; margin: .5rem 0 0; max-width: 46ch; }

/* --- the three-specialist rail (signature element) ---------------------- */
.rail { display: flex; gap: 0; margin: 1.6rem 0 2rem; }
.rail .stage { flex: 1; padding-right: 1rem; border-top: 2px solid var(--line); padding-top: .7rem; }
.rail .stage.done   { border-top-color: var(--sage); }
.rail .stage.active { border-top-color: var(--ink); }
.rail .stage .step {
    font-size: .68rem; letter-spacing: .12em; text-transform: uppercase;
    color: var(--ink-soft); font-weight: 600;
}
.rail .stage .who { font-family: 'Newsreader', serif; font-size: 1.05rem; margin-top: .15rem; }
.rail .stage .what { font-size: .78rem; color: var(--ink-soft); line-height: 1.35; margin-top: .2rem; }
.rail .stage.done .step { color: var(--sage); }

/* --- cards -------------------------------------------------------------- */
.card {
    background: var(--card); border: 1px solid var(--line); border-radius: 10px;
    padding: 1.1rem 1.25rem; margin-bottom: 1rem;
}
.card h4 { font-family: 'Newsreader', serif; font-size: 1.15rem; margin: 0 0 .4rem; font-weight: 500; }
.card p { color: var(--ink-soft); font-size: .9rem; margin: 0; line-height: 1.5; }

.safety {
    background: #FBF3F0; border: 1px solid #EBD3CA; border-left: 3px solid var(--rust);
    border-radius: 8px; padding: 1rem 1.1rem;
}
.safety h4 { font-family: 'Newsreader', serif; color: var(--rust); margin: 0 0 .5rem; font-size: 1.05rem; }
.safety ul { margin: 0; padding-left: 1.1rem; color: var(--ink-soft); font-size: .88rem; line-height: 1.65; }

/* --- inputs ------------------------------------------------------------- */
.stTextArea textarea, .stTextInput input {
    background: var(--card); border: 1px solid var(--line) !important;
    border-radius: 8px; font-family: 'Inter', sans-serif; color: var(--ink);
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--sage) !important; box-shadow: 0 0 0 3px var(--sage-dim) !important;
}
label, .stSlider label, .stMultiSelect label { font-weight: 500 !important; font-size: .9rem !important; }

div[data-testid="stForm"] { border: 1px solid var(--line); border-radius: 12px; padding: 1.4rem 1.5rem; background: var(--card); }

.stButton > button, .stDownloadButton > button, div[data-testid="stFormSubmitButton"] > button {
    background: var(--ink); color: #fff; border: none; border-radius: 8px;
    padding: .6rem 1.4rem; font-weight: 500; font-size: .92rem; transition: background .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
    background: var(--sage); color: #fff;
}
.stButton > button:focus-visible, div[data-testid="stFormSubmitButton"] > button:focus-visible {
    outline: 3px solid var(--sage-dim); outline-offset: 2px;
}

/* --- results ------------------------------------------------------------ */
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { font-weight: 500; font-size: .93rem; padding: .4rem 0; }
.stTabs [aria-selected="true"] { color: var(--ink) !important; }

section[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid var(--line); }
section[data-testid="stSidebar"] h2 { font-size: 1.15rem; }

@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
@media (max-width: 640px) { .rail { flex-direction: column; gap: .9rem; } h1 { font-size: 2rem; } }
</style>
"""
st.markdown(THEME_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #

MODELS = ["gpt-4o", "gpt-4o-mini", "gpt-4.1", "gpt-4.1-mini"]

SYMPTOMS = [
    "Anxiety", "Low mood", "Trouble sleeping", "Fatigue", "Loss of interest",
    "Trouble concentrating", "Appetite changes", "Withdrawing from people",
    "Mood swings", "Physical tension or pain", "Irritability", "Racing thoughts",
]

SUPPORTS = ["Family", "Friends", "Partner", "Therapist or counsellor",
            "Doctor", "Support group", "Faith community", "Nobody right now"]

# Phrases that mean this stops being a planning exercise and becomes a
# "please talk to a human right now" moment.
CRISIS_PATTERNS = [
    r"\bkill(ing)?\s+my\s*self\b", r"\bsuicid", r"\bend(ing)?\s+(my|it all|my own)\s*life\b",
    r"\bwant(ing)?\s+to\s+die\b", r"\bbetter\s+off\s+dead\b", r"\bno\s+reason\s+to\s+live\b",
    r"\bself[\s-]?harm", r"\bhurt(ing)?\s+my\s*self\b", r"\bcut(ting)?\s+my\s*self\b",
    r"\bdon'?t\s+want\s+to\s+(be\s+here|wake\s+up)\b", r"\btake\s+my\s+own\s+life\b",
]

HELPLINE_HTML = """
<div class="safety">
  <h4>Talking to a person helps more than a plan right now</h4>
  <ul>
    <li><strong>India</strong> — Tele-MANAS: <strong>14416</strong> (24/7, free, many languages) · AASRA: 9820466726</li>
    <li><strong>US &amp; Canada</strong> — Suicide &amp; Crisis Lifeline: call or text <strong>988</strong></li>
    <li><strong>UK &amp; Ireland</strong> — Samaritans: <strong>116 123</strong></li>
    <li><strong>Anywhere</strong> — findahelpline.com lists services by country</li>
    <li>If someone is in immediate danger, contact local emergency services.</li>
  </ul>
</div>
"""

SHARED_RULES = """
Ground rules you always follow:
- Speak directly to the person as "you". Warm, plain, unhurried. No bullet-point avalanche.
- You are not diagnosing. Never name a disorder as fact; describe patterns instead.
- Never suggest anything that uses pain, cold shock, restriction, or discomfort as a coping tool.
- Do not give calorie, weight, fasting or intense-exercise targets.
- Respect the person's energy. Offer options from "takes 60 seconds" upward.
- If what they wrote suggests they may be unsafe, say so gently and point them
  toward a helpline or a trusted person before anything else.
- Use short markdown sections. Around 350-450 words. No preamble about being an AI.
"""

AGENTS = [
    {
        "key": "assessment",
        "label": "Understanding",
        "step": "One",
        "blurb": "Reflects back what you described and names the patterns in it.",
        "heading": "What I'm hearing",
        "system": (
            "You are an experienced, warm mental health clinician writing the first section "
            "of a supportive summary.\n"
            "Do this:\n"
            "1. Acknowledge, briefly and without flattery, what it took to write this down.\n"
            "2. Reflect their emotional state back accurately, in their own register.\n"
            "3. Name the patterns you notice across sleep, stress, symptoms and recent events, "
            "and how they may be feeding each other.\n"
            "4. Say plainly what looks like an ordinary human response to hard circumstances, "
            "and what would be worth a professional's eyes.\n"
            "5. End with two or three open questions they could sit with or bring to a clinician.\n"
            "Start your reply with '## What I'm hearing'.\n" + SHARED_RULES
        ),
    },
    {
        "key": "action",
        "label": "This week",
        "step": "Two",
        "blurb": "Turns that into small, concrete things to try in the next seven days.",
        "heading": "This week",
        "system": (
            "You are a practical support and resources specialist writing the second section.\n"
            "Do this:\n"
            "1. Give three to five coping strategies with evidence behind them, matched to what "
            "they actually described, each with a one-line 'how to do it'.\n"
            "2. Sketch a realistic day — a morning anchor, a midday reset, an evening wind-down — "
            "with rough timings, not a rigid schedule.\n"
            "3. Cover sleep specifically if their sleep is off, using standard sleep-hygiene guidance.\n"
            "4. Name the routes to real-world help (GP or physician, low-cost or sliding-scale "
            "counselling, employer or student services, peer groups) and acknowledge the real "
            "barriers of cost, waiting lists, and stigma.\n"
            "5. Mark one single smallest-possible step for a day when capacity is near zero.\n"
            "Do not repeat the previous section's analysis.\n"
            "Start your reply with '## This week'.\n" + SHARED_RULES
        ),
    },
    {
        "key": "followup",
        "label": "The longer arc",
        "step": "Three",
        "blurb": "Sets up what to keep an eye on over the months ahead.",
        "heading": "The longer arc",
        "system": (
            "You are a recovery planner writing the closing section.\n"
            "Do this:\n"
            "1. Lay out a gentle four-to-twelve week arc with markers that are about capacity and "
            "connection, not performance.\n"
            "2. Suggest one lightweight way to track how things are going that fits the habits they "
            "described — nothing that becomes another chore.\n"
            "3. Name their likely early-warning signs, drawn from what they wrote, and what to do "
            "when one appears.\n"
            "4. Help them map who is already in their corner and one relationship worth rebuilding.\n"
            "5. Normalise setbacks and give one self-compassion practice for a bad week.\n"
            "6. Close with a short, honest paragraph — no cheerleading.\n"
            "Do not repeat earlier sections.\n"
            "Start your reply with '## The longer arc'.\n" + SHARED_RULES
        ),
    },
]


# --------------------------------------------------------------------------- #
# State
# --------------------------------------------------------------------------- #

def init_state() -> None:
    st.session_state.setdefault("output", {})
    st.session_state.setdefault("profile", "")
    st.session_state.setdefault("generated_at", None)
    st.session_state.setdefault("crisis_flag", False)


init_state()


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def looks_like_crisis(*texts: str) -> bool:
    blob = " ".join(t for t in texts if t).lower()
    return any(re.search(p, blob) for p in CRISIS_PATTERNS)


def build_profile(feelings: str, sleep: int, stress: int, supports: list[str],
                  changes: str, symptoms: list[str], goal: str) -> str:
    return (
        f"In their own words: {feelings.strip()}\n"
        f"Sleep: about {sleep} hours a night\n"
        f"Stress right now: {stress} out of 10\n"
        f"People they can lean on: {', '.join(supports) if supports else 'none mentioned'}\n"
        f"Recent life changes: {changes.strip() or 'none mentioned'}\n"
        f"What they are noticing: {', '.join(symptoms) if symptoms else 'none selected'}\n"
        f"What they want out of this: {goal.strip() or 'not specified'}"
    )


def render_rail(active: int = -1, done: int = -1) -> str:
    """active/done are indices; done means 'completed up to and including'."""
    cells = []
    for i, a in enumerate(AGENTS):
        cls = "done" if i <= done else ("active" if i == active else "")
        cells.append(
            f'<div class="stage {cls}"><div class="step">{a["step"]}</div>'
            f'<div class="who">{a["label"]}</div>'
            f'<div class="what">{a["blurb"]}</div></div>'
        )
    return f'<div class="rail">{"".join(cells)}</div>'


def stream_stage(client: OpenAI, model: str, agent: dict, profile: str,
                 prior: dict, target) -> str:
    """Run one specialist, streaming into `target`. Returns the full text."""
    context = ""
    for done_key, done_text in prior.items():
        context += f"\n\n--- Already written ({done_key}) ---\n{done_text[:2500]}"

    user_msg = (
        "Here is what the person shared.\n\n"
        f"{profile}\n"
        f"{context}\n\n"
        "Write your section now."
    )

    stream = client.chat.completions.create(
        model=model,
        temperature=0.6,
        max_tokens=1100,
        messages=[
            {"role": "system", "content": agent["system"]},
            {"role": "user", "content": user_msg},
        ],
        stream=True,
    )

    buffer = ""
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content or ""
        if piece:
            buffer += piece
            target.markdown(buffer)
    return buffer.strip()


def report_markdown() -> str:
    stamp = st.session_state.generated_at or datetime.now().strftime("%d %B %Y, %H:%M")
    parts = [f"# Wellbeing support plan\n_Generated {stamp}_\n"]
    for a in AGENTS:
        text = st.session_state.output.get(a["key"])
        if text:
            parts.append(text)
    parts.append(
        "\n---\n_This was written by an AI tool. It is not a diagnosis and does not "
        "replace care from a qualified professional._\n"
    )
    return "\n\n".join(parts)


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #

with st.sidebar:
    st.markdown("## Setup")
    api_key = st.text_input(
        "OpenAI API key",
        type="password",
        placeholder="sk-...",
        help="Used only for this session. It is never stored or logged.",
    )
    model = st.selectbox("Model", MODELS, index=0)

    st.divider()
    st.markdown("### Before you start")
    st.markdown(
        "<p style='font-size:.85rem;color:#4A5C60;line-height:1.55'>"
        "This is a reflection tool, not care. It cannot diagnose you, it does not "
        "know your history, and it can be wrong. If something here doesn't fit you, "
        "trust yourself over the text.</p>",
        unsafe_allow_html=True,
    )
    st.markdown(HELPLINE_HTML, unsafe_allow_html=True)

    if st.session_state.output:
        st.divider()
        if st.button("Clear this plan", use_container_width=True):
            st.session_state.output = {}
            st.session_state.profile = ""
            st.session_state.generated_at = None
            st.session_state.crisis_flag = False
            st.rerun()


# --------------------------------------------------------------------------- #
# Masthead
# --------------------------------------------------------------------------- #

st.markdown(
    """
    <div class="masthead">
      <div class="eyebrow">A quiet place to think</div>
      <h1>Mental Wellbeing Companion</h1>
      <p class="lede">Tell it how things have actually been. Three specialists read what you
      wrote in turn — one to understand it, one for the week ahead, one for the months after.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(render_rail(), unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# Input form
# --------------------------------------------------------------------------- #

with st.form("intake", clear_on_submit=False):
    feelings = st.text_area(
        "How have things actually been lately?",
        height=140,
        placeholder="Write it however it comes out — messy is fine.",
    )

    left, right = st.columns(2)
    with left:
        sleep = st.slider("Hours of sleep, most nights", 0, 12, 7)
        symptoms = st.multiselect("What you've been noticing", SYMPTOMS)
    with right:
        stress = st.slider("Stress right now", 1, 10, 5)
        supports = st.multiselect("Who you can lean on", SUPPORTS)

    changes = st.text_area(
        "Anything that shifted recently?",
        height=80,
        placeholder="A move, a job, a loss, an ending, an exam — anything that moved the ground.",
    )
    goal = st.text_input(
        "What would make this worth your time?",
        placeholder="e.g. sleeping again, feeling less on edge, knowing whether to see someone",
    )

    submitted = st.form_submit_button("Write my plan")


# --------------------------------------------------------------------------- #
# Run
# --------------------------------------------------------------------------- #

if submitted:
    if not api_key:
        st.error("Add your OpenAI API key in the sidebar to continue.")
    elif len(feelings.strip()) < 15:
        st.error("Write a little more in the first box — a sentence or two is enough to work with.")
    elif looks_like_crisis(feelings, changes, goal):
        st.session_state.crisis_flag = True
        st.markdown(HELPLINE_HTML, unsafe_allow_html=True)
        st.warning(
            "Some of what you wrote sounds heavier than a planning tool should handle. "
            "I've stopped here on purpose — please reach out to one of the lines above, or to "
            "someone you trust, before working through a plan. You deserve a real person for this."
        )
    else:
        st.session_state.crisis_flag = False
        profile = build_profile(feelings, sleep, stress, supports, changes, symptoms, goal)
        st.session_state.profile = profile
        st.session_state.output = {}

        client = OpenAI(api_key=api_key)
        rail_slot = st.empty()
        results: dict[str, str] = {}

        try:
            for i, agent in enumerate(AGENTS):
                rail_slot.markdown(render_rail(active=i, done=i - 1), unsafe_allow_html=True)
                st.markdown(f"#### {agent['heading']}")
                slot = st.empty()
                with st.spinner(f"{agent['label']} — thinking it through…"):
                    text = stream_stage(client, model, agent, profile, results, slot)
                if not text:
                    raise RuntimeError(f"The {agent['label']} step came back empty.")
                results[agent["key"]] = text

            rail_slot.markdown(render_rail(done=len(AGENTS) - 1), unsafe_allow_html=True)
            st.session_state.output = results
            st.session_state.generated_at = datetime.now().strftime("%d %B %Y, %H:%M")
            st.rerun()

        except AuthenticationError:
            st.error("That API key was rejected. Check it in the sidebar and try again.")
        except RateLimitError:
            st.error("The API is rate-limited or the account is out of credit. Wait a moment, then retry.")
        except APIConnectionError:
            st.error("Couldn't reach the API. Check your internet connection and try again.")
        except APIStatusError as e:
            st.error(f"The API returned an error ({e.status_code}). Try a different model or retry shortly.")
        except Exception as e:  # last resort so the app never dies silently
            st.error(f"Something went wrong: {e}")


# --------------------------------------------------------------------------- #
# Saved results (survive reruns)
# --------------------------------------------------------------------------- #

if st.session_state.output:
    st.markdown(render_rail(done=len(AGENTS) - 1), unsafe_allow_html=True)
    st.caption(f"Written {st.session_state.generated_at}")

    tabs = st.tabs([a["label"] for a in AGENTS])
    for tab, agent in zip(tabs, AGENTS):
        with tab:
            st.markdown(st.session_state.output.get(agent["key"], "_Nothing here._"))

    st.divider()
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.download_button(
            "Download as markdown",
            data=report_markdown(),
            file_name=f"wellbeing-plan-{datetime.now():%Y-%m-%d}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_b:
        st.markdown(
            "<p style='font-size:.83rem;color:#4A5C60;padding-top:.55rem'>"
            "Take what fits, leave what doesn't. If any of it feels off, that's useful "
            "information to bring to a real clinician.</p>",
            unsafe_allow_html=True,
        )
