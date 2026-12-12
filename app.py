
import json
import os
from datetime import datetime

import plotly.express as px
import streamlit as st
from google import genai


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DecideAI | Think Clearly",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #090b14;
    color: #f5f5fa;
}

[data-testid="stSidebar"] {
    background: #101321;
    border-right: 1px solid #252a40;
}

.hero {
    padding: 28px;
    border: 1px solid #34304f;
    border-radius: 18px;
    background: linear-gradient(120deg, #17172c, #111b30);
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 5px;
}

.hero p {
    color: #a7a9c5;
    font-size: 16px;
}

.section-title {
    font-size: 22px;
    font-weight: 700;
    margin-top: 20px;
}

.metric-card {
    background: #15192a;
    border: 1px solid #292f49;
    border-radius: 14px;
    padding: 18px;
    text-align: center;
}

.metric-number {
    font-size: 30px;
    font-weight: 800;
    color: #a78bfa;
}

.metric-label {
    color: #a6abc4;
    font-size: 13px;
}

div.stButton > button {
    background: linear-gradient(90deg, #7657e8, #9b69ed);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 45px;
}

div.stButton > button:hover {
    border: 1px solid #c4b5fd;
    color: white;
}

div[data-testid="stForm"] {
    background: #111525;
    border: 1px solid #292f49;
    border-radius: 15px;
    padding: 20px;
}

.stTextInput input, .stTextArea textarea {
    background: #171c2d;
    color: white;
}

hr {
    border-color: #292f49;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "decision_history" not in st.session_state:
    st.session_state.decision_history = []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown("## 🧠 DecideAI")
    st.caption("Your personal decision intelligence platform")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Decision Studio", "About DecideAI"]
    )

    st.divider()
    st.caption("THINK CLEARLY. CHOOSE CONFIDENTLY.")
    st.caption("Version 1.0 | MVP")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>Decide<span style="color:#a78bfa;">AI</span></h1>
    <p>Turn complicated choices into clear, confident decisions.</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DECISION STUDIO
# --------------------------------------------------

if page == "Decision Studio":

    st.markdown("### ✨ What decision are you trying to make?")
    st.write(
        "Describe your situation, compare your options, "
        "and let DecideAI help you understand the trade-offs."
    )

    with st.form("decision_form"):

        decision_title = st.text_input(
            "Decision title",
            placeholder="Example: Which laptop should I buy?"
        )

        situation = st.text_area(
            "Describe your situation",
            placeholder="Explain what you are deciding and what matters to you...",
            height=100
        )

        st.markdown("#### Your options")

        number_of_options = st.selectbox(
            "How many options do you want to compare?",
            [2, 3],
            index=0
        )

        option_names = []
        option_descriptions = []

        for i in range(number_of_options):
            st.markdown(f"**Option {i + 1}**")

            name = st.text_input(
                f"Option {i + 1} name",
                placeholder=f"Example: Option {i + 1}",
                key=f"option_name_{i}"
            )

            description = st.text_area(
                f"Details about Option {i + 1}",
                placeholder="Add price, features, benefits or other details...",
                height=75,
                key=f"option_description_{i}"
            )

            option_names.append(name)
            option_descriptions.append(description)

        st.divider()
        st.markdown("#### 🎯 Set your priorities")
        st.caption("Choose how important each factor is to your decision.")

        priority_columns = st.columns(4)

        criteria = [
            "Affordability",
            "Quality",
            "Long-term value",
            "Convenience"
        ]

        weights = {}

        for i, criterion in enumerate(criteria):
            with priority_columns[i]:
                weights[criterion] = st.slider(
                    criterion,
                    min_value=1,
                    max_value=10,
                    value=5,
                    key=f"weight_{criterion}"
                )

        st.divider()
        st.markdown("#### 📊 Rate each option")
        st.caption(
            "Give each option a score from 1 (poor) to 10 (excellent) "
            "for every factor. Use the same standards for all options."
        )

        ratings = {}

        for i in range(number_of_options):
            st.markdown(f"**{option_names[i] or f'Option {i + 1}'}**")

            rating_columns = st.columns(4)
            ratings[i] = {}

            for j, criterion in enumerate(criteria):
                with rating_columns[j]:
                    ratings[i][criterion] = st.slider(
                        criterion,
                        min_value=1,
                        max_value=10,
                        value=5,
                        key=f"rating_{i}_{criterion}"
                    )

        submitted = st.form_submit_button(
            "✨ Analyze My Decision",
            use_container_width=True
        )


    # --------------------------------------------------
    # ANALYSIS
    # --------------------------------------------------

    if submitted:

        if not decision_title.strip():
            st.error("Please enter a decision title.")

        elif not situation.strip():
            st.error("Please describe your situation.")

        elif any(not name.strip() for name in option_names):
            st.error("Please enter a name for every option.")

        else:
            total_weight = sum(weights.values())

            scores = {}

            for i, name in enumerate(option_names):
                weighted_score = sum(
                    ratings[i][criterion] * weights[criterion]
                    for criterion in criteria
                ) / total_weight

                scores[name] = round(weighted_score, 2)

            ranked_options = sorted(
                scores.items(),
                key=lambda item: item[1],
                reverse=True
            )

            st.session_state.result = {
                "title": decision_title,
                "situation": situation,
                "options": option_names,
                "descriptions": option_descriptions,
                "weights": weights,
                "ratings": ratings,
                "scores": scores,
                "ranking": ranked_options
            }

    # --------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------

    if st.session_state.result:

        result = st.session_state.result

        st.divider()
        st.markdown("## 📈 Your Decision Analysis")

        first_option, first_score = result["ranking"][0]

        metric_columns = st.columns(3)

        with metric_columns[0]:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-number">{len(result["options"])}</div>'
                f'<div class="metric-label">Options compared</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        with metric_columns[1]:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-number">{first_score}/10</div>'
                f'<div class="metric-label">Highest weighted score</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        with metric_columns[2]:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-number">AI</div>'
                f'<div class="metric-label">Reasoning assistant</div>'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown("### 🏆 Weighted Score Comparison")

        chart_data = {
            "Option": list(result["scores"].keys()),
            "Score": list(result["scores"].values())
        }

        fig = px.bar(
            chart_data,
            x="Option",
            y="Score",
            color="Score",
            color_continuous_scale=["#5551a8", "#a78bfa"],
            range_y=[0, 10],
            text_auto=".2f"
        )

        fig.update_layout(
            paper_bgcolor="#090b14",
            plot_bgcolor="#090b14",
            font_color="#eeeeff",
            showlegend=False,
            yaxis_title="Weighted score out of 10",
            xaxis_title=""
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 🧠 AI Decision Advisor")

        if st.button("Generate AI Recommendation", use_container_width=True):

            api_key = st.secrets.get("GEMINI_API_KEY", None)

            if not api_key:
                st.error(
                    "Gemini API key is missing. "
                    "We'll add it securely before deployment."
                )

            else:
                try:
                    client = genai.Client(api_key=api_key)

                    prompt = f"""
You are DecideAI, an objective decision-support assistant.

DECISION:
{result['title']}

SITUATION:
{result['situation']}

OPTIONS AND DETAILS:
{json.dumps(result['descriptions'], indent=2)}

WEIGHTED SCORES:
{json.dumps(result['scores'], indent=2)}

USER PRIORITIES:
{json.dumps(result['weights'], indent=2)}

USER RATINGS:
{json.dumps(result['ratings'], indent=2)}

Please provide:

1. A clear comparison of all options.
2. Benefits and drawbacks of each option.
3. Possible risks and hidden considerations.
4. Which option has the highest mathematical score.
5. Your reasoned recommendation based on the user's priorities.
6. What could change the recommendation.
7. Any missing information that could affect the decision.

Be balanced, practical and transparent.
Do not invent facts that are not provided.
Explain uncertainty where necessary.
Do not present your recommendation as a guaranteed answer.
"""

                    with st.spinner("DecideAI is thinking through your options..."):

                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt
                        )

                    st.session_state.ai_analysis = response.text

                except Exception as error:
                    st.error(f"AI analysis failed: {error}")

        if "ai_analysis" in st.session_state:
            st.markdown(st.session_state.ai_analysis)

        st.info(
            f"Your highest mathematical score is **{first_option}**. "
            "The AI analysis can explain trade-offs, but the final "
            "decision is always yours."
        )

        if st.button("💾 Save This Decision"):
            record = {
                "title": result["title"],
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "scores": result["scores"]
            }

            st.session_state.decision_history.append(record)

            st.success("Decision saved in this session!")


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

elif page == "About DecideAI":

    st.markdown("## About DecideAI")

    st.write("""
    DecideAI is an AI-powered decision intelligence application
    designed to help people make more informed choices.

    Instead of simply telling users what to choose, DecideAI
    combines mathematical scoring and AI reasoning to explain
    the benefits, drawbacks, risks and trade-offs of different options.
    """)

    st.markdown("### Core capabilities")

    st.markdown("""
    - **Smart comparison:** Compare multiple choices.
    - **Weighted scoring:** Evaluate options using personal priorities.
    - **AI reasoning:** Understand advantages and disadvantages.
    - **Risk analysis:** Identify possible risks and missing information.
    - **Decision support:** Make choices with greater clarity.
    """)

    st.divider()

    st.caption("DecideAI | Think Clearly. Choose Confidently.")
