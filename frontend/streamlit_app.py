import streamlit as st
import requests

API_URL = "http://localhost:5001/api"

st.set_page_config(page_title="CXBot – Digital Banking Assistant", page_icon="🏦", layout="centered")

# --- Styling ---
st.markdown("""
<style>
    .stChatMessage { border-radius: 12px; }
    div[data-testid="stChatMessageContent"] p { margin: 0; }
</style>
""", unsafe_allow_html=True)

st.title("🏦 CXBot")
st.caption("Your AI-powered digital banking assistant")

# --- Session state ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = "streamlit-default"

# --- Sidebar ---
with st.sidebar:
    st.header("About")
    st.markdown(
        "CXBot is a proof-of-concept AI assistant for digital banking. "
        "It can answer FAQs, look up account info, and recommend products."
    )
    st.divider()
    st.subheader("Try asking:")
    for q in [
        "What are your savings account options?",
        "Show me my account balances",
        "How do I reset my password?",
        "Recommend a credit card for travel",
    ]:
        if st.button(q, use_container_width=True):
            st.session_state.pending_question = q

    st.divider()
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = f"streamlit-{id(st)}"
        st.rerun()

# --- Chat history ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Handle input (typed or sidebar button) ---
user_input = st.chat_input("Ask CXBot anything about banking…")

if "pending_question" in st.session_state:
    user_input = st.session_state.pending_question
    del st.session_state.pending_question

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                resp = requests.post(
                    f"{API_URL}/chat",
                    json={"message": user_input, "session_id": st.session_state.session_id},
                    timeout=120,
                )
                if resp.ok:
                    data = resp.json()
                    reply = data.get("reply", "No reply received.")
                else:
                    try:
                        err = resp.json().get("error", resp.text)
                    except ValueError:
                        err = resp.text or f"HTTP {resp.status_code}"
                    reply = f"⚠️ Error: {err}"
            except requests.ConnectionError:
                reply = "⚠️ Cannot reach the backend. Make sure `flask run` is running on port 5000."
            except Exception as e:
                reply = f"⚠️ {e}"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})
