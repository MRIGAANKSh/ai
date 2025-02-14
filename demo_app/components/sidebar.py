import streamlit as st
import os
from dotenv import load_dotenv

from demo_app.components.faq import faq

def set_huggingface_token(token: str):
    """Sets Hugging Face API token in session state and environment variables."""
    st.session_state["HUGGINGFACE_ACCESS_TOKEN"] = token
    os.environ["HUGGINGFACE_ACCESS_TOKEN"] = token
    st.session_state["HUGGINGFACE_CONFIGURED"] = True
    print("Hugging Face API token configured successfully!")


def sidebar():
    """Sidebar UI for configuring Hugging Face API token."""
    load_dotenv()
    with st.sidebar:

        try:
            hf_token = os.getenv("HUGGINGFACE_ACCESS_TOKEN")
            os.environ["HUGGINGFACE_ACCESS_TOKEN"] = hf_token
            st.session_state["HUGGINGFACE_CONFIGURED"] = True
            st.markdown("✅ Hugging Face API Token Configured!")
        except:
            st.markdown(
                "## How to use\n"
                "1. Enter your [Hugging Face API Token](https://huggingface.co/settings/tokens) below 🔑\n"
            )
            hf_token_input = st.text_input(
                "Hugging Face API Token",
                type="password",
                placeholder="Paste your HF token here (hf-...)",
                help="You can get your Hugging Face token from https://huggingface.co/settings/tokens.",
                value=st.session_state.get("HUGGINGFACE_ACCESS_TOKEN", ""),
            )
            if hf_token_input:
                set_huggingface_token(hf_token_input)

            if not st.session_state.get("HUGGINGFACE_CONFIGURED"):
                st.error("❌ Please configure your Hugging Face API token!")
            else:
                st.markdown("✅ Hugging Face API Token Configured!")

        st.markdown("---")
        st.markdown("# About")
        st.markdown("📖 This app is a template for an `embedchain-streamlit-app` example.")
        
        st.markdown("[Embedchain GitHub Repository](https://github.com/embedchain/embedchain)")
        st.markdown("---")

        st.markdown(" # Example: Demo Data")
       

        faq()
