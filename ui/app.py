"""
Voice-to-Agile MVP - Streamlit Application.
Multi-page router for the complete UI.
"""
import streamlit as st
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="Voice-to-Agile | AI Requirements Engineering",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "pipeline_state" not in st.session_state:
    st.session_state.pipeline_state = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "Input"
if "runner" not in st.session_state:
    st.session_state.runner = None

# Sidebar navigation
st.sidebar.title("🎯 Voice-to-Agile")
st.sidebar.markdown("*AI-Powered Requirements Engineering*")
st.sidebar.divider()

pages = {
    "📝 Input": "Input",
    "⚙️ Pipeline": "Pipeline",
    "📊 Explorer": "Explorer",
    "📥 Export": "Export",
}

for label, page_name in pages.items():
    if st.sidebar.button(label, use_container_width=True, 
                         type="primary" if st.session_state.current_page == page_name else "secondary"):
        st.session_state.current_page = page_name
        st.rerun()

# Status indicator in sidebar
st.sidebar.divider()
state = st.session_state.pipeline_state
if state:
    stage = state.get("current_stage", "Not started")
    st.sidebar.success(f"Stage: {stage}")
    errors = state.get("errors", [])
    if errors:
        st.sidebar.error(f"{len(errors)} error(s)")
else:
    st.sidebar.info("No pipeline run yet")

# Check API key
api_key = os.getenv("OPENAI_API_KEY", "")
if not api_key:
    st.sidebar.warning("⚠️ OPENAI_API_KEY not set")

# Route to selected page
if st.session_state.current_page == "Input":
    from ui.page_input import render
    render()
elif st.session_state.current_page == "Pipeline":
    from ui.page_pipeline import render
    render()
elif st.session_state.current_page == "Explorer":
    from ui.page_explorer import render
    render()
elif st.session_state.current_page == "Export":
    from ui.page_export import render
    render()
