
import streamlit as st
from groq import Groq
import json
import os

st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="centered"
)

st.title("🧠 AI Quiz Generator")
st.write("Create intelligent quizzes on any subject using AI.")

# API Configuration
api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))

if not api_key:
    st.error("Groq API key is not configured.")
    st.stop()

client = Groq(api_key=api_key)

# Quiz settings
st.subheader("Quiz Settings")

topic = st.text_input(
    "Enter your topic",
    placeholder="e.g. Artificial Intelligence"
)

number = st.selectbox(
    "Number of questions",
    [5, 10, 15, 20]
)

difficulty = st.selectbox(
    "Difficulty level",
    ["Easy", "Medium", "Hard"]
)

if st.button("Generate Quiz", type="primary"):

    if not topic.strip():
        st.warning("Please enter a topic.")
        st.stop()

    prompt = f"""
    Create {number} multiple-choice quiz questions
    about {topic}. Difficulty: {difficulty}.

    Return ONLY valid JSON in this exact format:
    {{
      "questions": [
        {{
          "question": "Question text",
          "options": {{
            "A": "Option A",
            "B": "Option B",
            "C": "Option C",
            "D": "Option D"
          }},
          "answer": "A",
          "explanation": "Explanation"
        }}
      ]
    }}
    """

    try:
        with st.spinner("AI is preparing your quiz..."):

            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}
            )

            quiz_data = json.loads(
                response.choices[0].message.content
            )

            st.session_state.quiz = quiz_data["questions"]
            st.session_state.submitted = False
            st.session_state.topic = topic

    except Exception as e:
        st.error(f"Unable to generate quiz: {e}")

# Display quiz
if "quiz" in st.session_state:

    st.divider()
    st.subheader(f"Quiz: {st.session_state.topic}")

    with st.form("quiz_form"):

        answers = {}

        for i, q in enumerate(st.session_state.quiz):

            st.markdown(f"**Q{i+1}. {q['question']}**")

            options = q["options"]

            answers[i] = st.radio(
                "Select your answer:",
                options=list(options.keys()),
                format_func=lambda x, opts=options:
                    f"{x}. {opts[x]}",
                key=f"question_{i}"
            )

            st.write("")

        submitted = st.form_submit_button("Submit Answers")

    if submitted:

        score = 0

        for i, q in enumerate(st.session_state.quiz):
            if answers[i] == q["answer"]:
                score += 1

        st.divider()
        st.subheader("Your Results")

        st.metric(
            "Your Score",
            f"{score} / {len(st.session_state.quiz)}"
        )

        percentage = score / len(st.session_state.quiz) * 100
        st.progress(percentage / 100)

        for i, q in enumerate(st.session_state.quiz):

            correct = answers[i] == q["answer"]

            st.markdown(
                f"**Q{i+1}. {q['question']}**"
            )

            if correct:
                st.success("Correct answer!")
            else:
                st.error(
                    f"Incorrect. Correct answer: {q['answer']}. "
                    f"{q['options'][q['answer']]}"
                )

            st.info(f"Explanation: {q['explanation']}")
