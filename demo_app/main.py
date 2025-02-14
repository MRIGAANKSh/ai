import utils.session
import sys
import os
import time
import streamlit as st
from dotenv import load_dotenv
from functools import partial
from demo_app.components.sidebar import sidebar
from embedchain import App as ecApp

sys.path.append(os.path.abspath('.'))

# Load environment variables
load_dotenv()

# Set Hugging Face API Token
if "HUGGINGFACE_ACCESS_TOKEN" not in st.session_state:
    st.session_state["HUGGINGFACE_ACCESS_TOKEN"] = os.getenv("HUGGINGFACE_ACCESS_TOKEN", "")

if not st.session_state["HUGGINGFACE_ACCESS_TOKEN"]:
    st.error("❌ Please configure your Hugging Face API Token!")
    st.stop()

# Configure EmbedChain with Hugging Face models
config = {
    'llm': {
        'provider': 'huggingface',
        'config': {
            'model': 'mistralai/Mistral-7B-Instruct-v0.2',
            'top_p': 0.5
        }
    },
    'embedder': {
        'provider': 'huggingface',
        'config': {
            'model': 'sentence-transformers/all-mpnet-base-v2'
        }
    }
}

# Initialize EmbedChain App
naval_chat_bot = ecApp.from_config(config=config)

def ingest_data_dynamic(n):
    """Ingests user-provided data dynamically."""
    try:
        for r in range(n):
            url_ = st.session_state.get(f"value_{r}")
            if url_:
                naval_chat_bot.add(url_)
        st.session_state["IS_BOT_READY"] = True
    except Exception as e:
        st.error(f"⚠️ Data ingestion failed: {e}")

def response_embedchain(query):
    """Fetches chatbot response using EmbedChain."""
    try:
        return naval_chat_bot.query(query)
    except Exception as e:
        return f"⚠️ Error fetching response: {e}"

def add_data_form(r):
    """Stores user input URLs in session state."""
    if f"value_{r}" in st.session_state:
        st.session_state[f"url_{r}"] = st.session_state[f"value_{r}"]

def add_form_row(row):
    """Generates a dynamic form field for user input."""
    with st.form(key=f'{row}-Form'):
        st.text_input(f"Enter Doc URL {row}:", key=f"value_{row}")
        st.form_submit_button("Add", on_click=partial(add_data_form, row))

def provide_data_dynamic():
    """Manages dynamic input for multiple data sources."""
    with st.expander("🔗 Add Data Sources", expanded=st.session_state.get("expander_state", True)):
        num_data_sources = st.slider('Select Number of Data Sources', min_value=1, max_value=10)
        for r in range(num_data_sources):
            add_form_row(r)
        if st.button("✅ Submit Data"):
            st.session_state["submit_data_form"] = True
        return num_data_sources

# Streamlit Page Configuration
st.set_page_config(
    page_title="📖 EmbedChain Chatbot",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded"
)
st.title("💬 AI-Powered Knowledge Chatbot")

sidebar()

num_data_sources = provide_data_dynamic()

if not st.session_state.get("submit_data_form"):
    st.warning("⚠️ Please submit the data form before proceeding.")
    st.stop()

st.markdown("✅ **Main App: Running**")

# Data Ingestion
if not st.session_state.get("IS_BOT_READY"):
    with st.spinner('⌛ Processing data ingestion...'):
        ingest_data_dynamic(num_data_sources)
    st.success('✅ Data ingestion complete!')

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "👋 Hello! How can I assist you today?"}]

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input Processing
if user_input := st.chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("user"):
        st.markdown(user_input)
    
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        with st.spinner('🤖 Generating response...'):
            assistant_response = response_embedchain(user_input)

        for chunk in assistant_response.split():
            full_response += chunk + " "
            time.sleep(0.05)
            message_placeholder.markdown(full_response + "▌")
        
        message_placeholder.markdown(full_response)
    
    st.session_state.messages.append({"role": "assistant", "content": full_response})
