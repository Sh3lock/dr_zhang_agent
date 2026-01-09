import streamlit as st
import json
import os
import sys
from pathlib import Path

# Add project root to sys.path so we can import from src
root_path = Path(__file__).parent.parent
sys.path.append(str(root_path))

import pandas as pd
from dotenv import load_dotenv

# Load env vars from .env file immediately
load_dotenv()

from src.agent_graph import build_agent
from langchain_core.messages import HumanMessage

st.set_page_config(page_title="Dr. Zhang - Chemical Expert", layout="wide")

# --- Sidebar: Config & Data ---
st.sidebar.title("Dr. Zhang 🧪")
st.sidebar.markdown("### Config")

# Check if Key is already in Env (from .env)
env_key = os.environ.get("OPENAI_API_KEY")
if not env_key:
    api_key = st.sidebar.text_input("OpenAI/DashScope API Key", type="password")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
else:
    st.sidebar.success("✅ API Key Loaded from .env")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Material Knowledge Base")

# Load Data for display
data_path = Path(__file__).parent.parent / "data" / "material_database.json"
if data_path.exists():
    with open(data_path, "r", encoding="utf-8") as f:
        db_data = json.load(f)
    
    materials = db_data.get("materials", [])
    df = pd.DataFrame([
        {
            "Grade": m["grade_name"], 
            "Price": m["price"]["value"], 
            "Source": m["price"]["source"],
            "Tags": ", ".join(m.get("tags", []))
        } 
        for m in materials
    ])
    st.sidebar.dataframe(df, use_container_width=True)
else:
    st.sidebar.error("Database not found! Run build_db.py")

# --- Main Interface ---
st.title("Chemical Formulation Expert Agent")
st.caption("Specializing in PE Films | Cost-Sensitive | No Nonsense")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
if prompt := st.chat_input("Ask Dr. Zhang (e.g., 'Optimize recipe for shrink film < 9500')"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not os.environ.get("OPENAI_API_KEY"):
        st.error("Please provide an OpenAI API Key in the sidebar.")
        st.stop()

    # Run Agent
    with st.chat_message("assistant"):
        with st.spinner("Dr. Zhang is calculating..."):
            try:
                graph = build_agent()
                # Initial State
                initial_state = {
                    "input_query": prompt,
                    "messages": [HumanMessage(content=prompt)],
                    "intent": "analyze", # Start
                    "extracted_constraints": {},
                    "candidates": [],
                    "recipe_result": {},
                    "safety_check": {},
                    "final_answer": ""
                }
                
                # Stream the output
                response_container = st.empty()
                final_answer = ""
                
                # Execute graph
                final_state = initial_state
                for event in graph.stream(initial_state):
                    # We can visualize steps here if we want
                    for key, value in event.items():
                        if key == "respond":
                            final_answer = value.get("final_answer", "")
                        # Log intermediate steps to expander
                        with st.status(f"Executing: {key}", expanded=False) as status:
                            st.json(value)
                            status.update(state="complete")
                
                response_container.markdown(final_answer)
                st.session_state.messages.append({"role": "assistant", "content": final_answer})
                
            except Exception as e:
                st.error(f"Error: {e}")
