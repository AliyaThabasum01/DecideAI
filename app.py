
import streamlit as st
import plotly.express as px
import pandas as pd
import json
from datetime import datetime
from google import genai

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="DecideAI | Decision Intelligence",
    page_icon="🧠",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: #090B12;
    color: #F5F5FA;
}
section[data-testid="stSidebar"] {
    background: #10131F;
    border-right: 1px solid #252A3B;
}
.hero {
    padding: 32px;
    border: 1px solid #292D43;
    border-radius: 22px;
    background: linear-gradient(120deg, #17172C, #101B2B);
    margin-bottom: 25px;
}
.hero h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 43px;
    margin: 0;
    color: #FFFFFF;
}
.hero p {
    color: #A8AEC5;
    font-size: 16px;
}
.metric-card {
    background: #141827;
    border: 1px solid #292F45;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 10px;
}
.metric-label {
    color: #9CA5BE;
    font-size: 13px;
}
.metric-value {
    font-size: 27px;
    font-weight: 700;
    color: #B7A5FF;
}
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    margin-top: 20px;
}
div.stButton > button {
    background: linear-gradient(90deg, #7957F5, #4C8DFF);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 45px;
}
div.stButton > button:hover {
    border: 1px solid #B7A5FF;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "analysis" not in st.session_state:
    st.session_state.analysis = ""

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🧠 DecideAI")
    st.caption("DECISION INTELLIGENCE")
    st.divider()

    st.markdown("### AI Configuration")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Your key is used for this session only. Do not share it."
    )

    st.caption("Get an API key from Google AI Studio.")
    st.markdown("[Open Google AI Studio](https://aistudio.google.com/apikey)")

    st.divider()
    st.markdown("### How it works")
    st.write("1. Describe your decision.")
    st.write("2. Add the options.")
    st.write("3. Set your priorities.")
    st.write("4. Compare scores.")
    st.write("5. Get AI insights.")

    st.divider()
    st.caption("DecideAI • Think Clearly. Choose Confidently.")

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>Think Clearly. Choose Confidently.</h1>
    <p>Your personal decision intelligence workspace.
    Compare possibilities, understand trade-offs, and make informed choices.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- DECISION INPUT ----------------
st.markdown('<div class="section-title">01 / Your Decision</div>',
            unsafe_allow_html=True)

decision = st.text_input(
    "What are you trying to decide?",
    placeholder="Example: Which laptop should I buy?"
)

context = st.text_area(
    "Additional context",
    placeholder="Tell us about your situation, budget, goals, or limitations...",
    height=90
)

# ---------------- OPTIONS ----------------
st.markdown('<div class="section-title">02 / Compare Your Options</div>',
            unsafe_allow_html=True)

st.caption("Enter at least two options. You can leave the remaining fields blank.")

option_names = []
option_names.append(st.text_input("Option 1", "Option A"))
option_names.append(st.text_input("Option 2", "Option B"))
option_names.append(st.text_input("Option 3 (optional)", ""))
option_names.append(st.text_input("Option 4 (optional)", ""))

options = [name.strip() for name in option_names if name.strip()]

# ---------------- PRIORITIES ----------------
st.markdown('<div class="section-title">03 / Set Your Priorities</div>',
            unsafe_allow_html=True)

st.caption("Choose how important each factor is to you.")

criteria = {
    "Cost / Affordability": 5,
    "Quality": 5,
    "Time / Convenience": 5,
    "Ease of Use": 5,
    "Long-term Value": 5
}

weights = {}
weight_columns = st.columns(5)

for i, (criterion, default) in enumerate(criteria.items()):
    with weight_columns[i]:
        weights[criterion] = st.slider(
            criterion,
            min_value=1,
            max_value=10,
            value=default,
            key=f"weight_{i}"
        )

# ---------------- OPTION RATINGS ----------------
st.markdown('<div class="section-title">04 / Rate Each Option</div>',
            unsafe_allow_html=True)

st.caption("Rate each option from 1 (poor) to 10 (excellent) for every factor.")

ratings = {}

if len(options) >= 2:
    for option_index, option in enumerate(options):
        with st.expander(f"📌 {option}", expanded=(option_index == 0)):
            ratings[option] = {}
            cols = st.columns(5)

            for i, criterion in enumerate(criteria.keys()):
                with cols[i]:
                    ratings[option][criterion] = st.slider(
                        criterion,
                        min_value=1,
                        max_value=10,
                        value=5,
                        key=f"rating_{option_index}_{i}"
                    )
else:
    st.info("Enter at least two options to start comparing.")

# ---------------- SCORING ENGINE ----------------
def calculate_scores(options, ratings, weights):
    total_weight = sum(weights.values())
    results = {}

    for option in options:
        weighted_total = sum(
            ratings[option][criterion] * weights[criterion]
            for criterion in weights
        )
        score = weighted_total / total_weight if total_weight else 0
        results[option] = round(score, 2)

    return results

# ---------------- RESULTS ----------------
st.markdown('<div class="section-title">05 / Decision Intelligence</div>',
            unsafe_allow_html=True)

if st.button("⚡ Analyze My Decision", use_container_width=True):

    if not decision.strip():
        st.error("Please describe your decision first.")
    elif len(options) < 2:
        st.error("Please enter at least two options.")
    else:
        scores = calculate_scores(options, ratings, weights)
        winner = max(scores, key=scores.get)

        st.session_state.scores = scores
        st.session_state.winner = winner
        st.session_state.analysis = ""

        st.success("Your comparison is ready!")

# ---------------- DISPLAY SCORES ----------------
if "scores" in st.session_state:
    scores = st.session_state.scores
    winner = st.session_state.winner

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">TOP SCORING OPTION</div>
            <div class="metric-value">{winner}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">WEIGHTED SCORE</div>
            <div class="metric-value">{scores[winner]}/10</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">OPTIONS COMPARED</div>
            <div class="metric-value">{len(scores)}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### 📊 Option Score Comparison")

    chart_data = pd.DataFrame({
        "Option": list(scores.keys()),
        "Score": list(scores.values())
    })

    fig = px.bar(
        chart_data,
        x="Option",
        y="Score",
        text="Score",
        range_y=[0, 10],
        color="Score",
        color_continuous_scale=["#5141A8", "#9B83FF", "#55B8FF"]
    )

    fig.update_layout(
        paper_bgcolor="#090B12",
        plot_bgcolor="#090B12",
        font_color="#E9EAF5",
        yaxis_title="Weighted score out of 10",
        xaxis_title="",
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### 📋 Detailed Comparison")

    comparison = pd.DataFrame(ratings).T
    comparison["Weighted Score"] = pd.Series(scores)
    st.dataframe(comparison, use_container_width=True)

    # ---------------- AI ANALYSIS ----------------
    st.markdown("### 🤖 AI Decision Advisor")

    if st.button("✨ Generate AI Recommendation", use_container_width=True):

        if not api_key.strip():
            st.warning("Enter your Gemini API key in the sidebar to use AI analysis.")
        else:
            try:
                client = genai.Client(api_key=api_key)

                prompt = f"""
You are DecideAI, an intelligent and balanced decision advisor.

USER'S DECISION:
{decision}

ADDITIONAL CONTEXT:
{context if context else "No additional context provided."}

OPTIONS AND RATINGS:
{json.dumps(ratings, indent=2)}

USER PRIORITY WEIGHTS:
{json.dumps(weights, indent=2)}

MATHEMATICAL SCORES:
{json.dumps(scores, indent=2)}

TOP SCORING OPTION:
{winner}

Provide a useful decision report with these sections:

1. EXECUTIVE SUMMARY
2. OPTION-BY-OPTION COMPARISON
3. KEY ADVANTAGES AND DISADVANTAGES
4. POTENTIAL RISKS AND HIDDEN TRADE-OFFS
5. WHAT-IF ANALYSIS: Explain how changing priorities could change the result.
6. FINAL RECOMMENDATION: Explain whether the highest-scoring option is a sensible choice and why.
7. IMPORTANT UNCERTAINTIES: Mention information that is missing.

Be honest. Do not invent facts about the options.
Explain that scores are based on user-entered ratings.
Do not present the recommendation as a guaranteed or objectively correct answer.
"""

                with st.spinner("DecideAI is analyzing your options..."):
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )

                st.session_state.analysis = response.text or "No response was returned."

            except Exception as error:
                st.error(f"AI analysis failed: {error}")

    if st.session_state.analysis:
        st.markdown(st.session_state.analysis)

        st.download_button(
            "⬇️ Download AI Report",
            data=st.session_state.analysis,
            file_name="DecideAI_Report.txt",
            mime="text/plain"
        )

    # ---------------- SAVE HISTORY ----------------
    if st.button("💾 Save This Decision"):
        record = {
            "decision": decision,
            "options": scores,
            "winner": winner,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        st.session_state.history.append(record)
        st.success("Decision saved in this session!")

# ---------------- HISTORY ----------------
st.divider()
st.markdown('<div class="section-title">06 / Decision History</div>',
            unsafe_allow_html=True)

if st.session_state.history:
    for item in reversed(st.session_state.history):
        with st.expander(f"🧠 {item['decision']} — {item['date']}"):
            st.write("**Top scoring option:**", item["winner"])
            st.json(item["options"])

    history_json = json.dumps(
        st.session_state.history,
        indent=2
    )

    st.download_button(
        "Download Decision History",
        data=history_json,
        file_name="decideai_history.json",
        mime="application/json"
    )
else:
    st.caption("Your saved decisions will appear here during this session.")

# ---------------- FOOTER ----------------
st.divider()
st.markdown(
    "<center style='color:#777F98'>DECIDEAI • THINK CLEARLY. CHOOSE CONFIDENTLY.</center>",
    unsafe_allow_html=True
)
