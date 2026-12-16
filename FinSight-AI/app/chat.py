
import os
import sys

import streamlit as st

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.agents.graph import run_agent


def render_chat():
    st.subheader("FinSight AI Financial Assistant")

    st.caption(
        "Ask questions about income, expenses, cash flow, "
        "categories, and financial forecasts."
    )

    profile = st.selectbox(
        "Financial profile",
        ["personal", "business"],
        key="chat_profile",
    )

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display conversation history.
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept a new question.
    prompt = st.chat_input(
        "Ask FinSight AI a financial question..."
    )

    if prompt:
        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt,
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your financial data..."):
                try:
                    response = run_agent(
                        question=prompt,
                        profile_type=profile,
                    )

                    st.markdown(response)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": response,
                    })

                except Exception as error:
                    error_message = (
                        f"Unable to process your question: {error}"
                    )

                    st.error(error_message)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": error_message,
                    })

    if st.button("Clear conversation"):
        st.session_state.chat_messages = []
        st.rerun()
