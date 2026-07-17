"""AI Investigation Page — Conversational vessel evidence exploration (US-06, US-13)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st

from backend.services import api_gateway
from backend.llm.client import is_configured
from backend.llm.services import investigate, summarize_vessel_evidence, recommend_options

st.set_page_config(page_title="AI Investigation — FDSS", page_icon="🤖", layout="wide")


@st.cache_resource
def initialize_data():
    return api_gateway.initialize_store()


store = initialize_data()

st.title("🤖 AI-Assisted Investigation")
st.caption("Conversational evidence exploration powered by Azure OpenAI")

if not is_configured():
    st.error(
        "⚠️ Azure OpenAI not configured. Set environment variables:\n"
        "- `AZURE_OPENAI_ENDPOINT`\n"
        "- `AZURE_OPENAI_KEY` (or `AZURE_OPENAI_API_KEY`)\n"
        "- `AZURE_OPENAI_DEPLOYMENT` (or `AZURE_OPENAI_CHAT_DEPLOYMENT`, defaults to gpt-4o)"
    )
    st.stop()

# Vessel selection
overview = api_gateway.get_fleet_overview(store)
vessel_options = {v["vessel_id"]: f"{v['vessel_name']} ({v['vessel_type']}) — Score: {v['attention_score']}"
                  for v in overview}

selected_id = st.selectbox("Select Vessel to Investigate", options=list(vessel_options.keys()),
                           format_func=lambda x: vessel_options[x])

st.divider()

# Quick actions
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("📝 Summarize Evidence", use_container_width=True):
        with st.spinner("Generating evidence summary..."):
            summary = summarize_vessel_evidence(store, selected_id)
            if summary:
                st.session_state[f"ai_summary_{selected_id}"] = summary
            else:
                st.error("LLM call failed")

with col2:
    if st.button("💡 Recommend Options", use_container_width=True):
        # Get top exposure for this vessel
        exps = store.exposures[store.exposures["vessel_id"] == selected_id]
        if not exps.empty:
            top_exp = exps.iloc[0]
            exp_text = f"{top_exp['rule_name']} ({top_exp['severity']}): {top_exp['evidence_summaries']}"
            with st.spinner("Generating decision options..."):
                options = recommend_options(store, selected_id, exp_text)
                if options:
                    st.session_state[f"ai_options_{selected_id}"] = options
                else:
                    st.error("LLM call failed")
        else:
            st.info("No active exposures for this vessel")

with col3:
    if st.button("🔄 Clear Chat", use_container_width=True):
        st.session_state[f"chat_history_{selected_id}"] = []
        st.rerun()

# Display summary if generated
if f"ai_summary_{selected_id}" in st.session_state:
    with st.expander("📝 AI Evidence Summary", expanded=True):
        st.markdown(st.session_state[f"ai_summary_{selected_id}"])
        st.caption("⚠️ AI-generated summary — verify against source evidence. Advisory only.")

# Display options if generated
if f"ai_options_{selected_id}" in st.session_state:
    with st.expander("💡 AI Decision Options", expanded=True):
        st.markdown(st.session_state[f"ai_options_{selected_id}"])
        st.caption("⚠️ AI-suggested options — human authority required for all decisions (C-OA-05).")

st.divider()

# --- Conversational Chat ---
st.subheader("💬 Investigate Evidence")
st.caption("Ask questions about this vessel's operational state, evidence, and exposures.")

# Initialize chat history
chat_key = f"chat_history_{selected_id}"
if chat_key not in st.session_state:
    st.session_state[chat_key] = []

# Display chat history
for msg in st.session_state[chat_key]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if user_input := st.chat_input("Ask about this vessel's evidence..."):
    # Add user message
    st.session_state[chat_key].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing evidence..."):
            response = investigate(
                store, selected_id,
                st.session_state[chat_key][:-1],  # history without current message
                user_input
            )
            if response:
                st.markdown(response)
                st.session_state[chat_key].append({"role": "assistant", "content": response})
            else:
                err = "I could not process that request. Please check Azure OpenAI configuration."
                st.error(err)
                st.session_state[chat_key].append({"role": "assistant", "content": err})

# Suggested questions
if not st.session_state[chat_key]:
    st.markdown("**Suggested questions:**")
    suggestions = [
        "What are the most urgent exposures and how much time do we have?",
        "Are there any conflicting data sources for this vessel?",
        "What is the maintenance status and are any spares at risk?",
        "Summarize the crew situation and rest hour compliance.",
        "What port notices affect our next port call?",
        "Is there any correlation between cyber events and vendor activity?",
        "What charter obligations are at risk from the current delay?",
    ]
    for s in suggestions:
        if st.button(s, key=f"sug_{hash(s)}"):
            st.session_state[chat_key].append({"role": "user", "content": s})
            st.rerun()
