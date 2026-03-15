"""
Page 1: Input - Text, Voice, or Document input for requirements.
"""
import streamlit as st
import os

SAMPLE_INPUT = """We need to build a Hospital Management System that handles patient registration, 
appointment scheduling, electronic health records (EHR), billing, and pharmacy management. 
The system should support roles for administrators, doctors, nurses, and patients.
It must comply with HIPAA regulations and SOC2 security standards.
The system should handle 500 concurrent users and integrate with existing lab systems.
We need a patient portal for appointment booking and accessing medical records."""


def render():
    st.title("📝 Requirements Input")
    st.markdown("Enter your requirements using text, voice, or document upload.")

    tab_text, tab_voice, tab_doc = st.tabs(["✏️ Text Input", "🎤 Voice Input", "📄 Document Upload"])

    with tab_text:
        st.markdown("#### Describe your system requirements")
        user_input = st.text_area(
            "Requirements Description",
            value="" if "text_input" not in st.session_state else st.session_state.text_input,
            height=250,
            placeholder="Describe the system you want to build...",
            key="req_text_area"
        )

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("📋 Load Sample Input", use_container_width=True):
                st.session_state.text_input = SAMPLE_INPUT
                st.rerun()
        with col2:
            if st.button("🚀 Start Pipeline", type="primary", use_container_width=True,
                         disabled=not user_input.strip()):
                _start_pipeline(user_input.strip(), "text")

    with tab_voice:
        st.markdown("#### Upload an audio recording")
        audio_file = st.file_uploader("Upload audio (MP3, WAV, M4A)", type=["mp3", "wav", "m4a"])
        
        if audio_file:
            st.audio(audio_file)
            if st.button("🎤 Transcribe & Start Pipeline", type="primary"):
                with st.spinner("Transcribing audio..."):
                    try:
                        from agents.transcriber import transcribe_bytes
                        transcript = transcribe_bytes(audio_file.getvalue(), audio_file.name)
                        st.success("Transcription complete!")
                        st.text_area("Transcribed text:", transcript, height=150)
                        _start_pipeline(transcript, "voice")
                    except Exception as e:
                        st.error(f"Transcription failed: {e}")

    with tab_doc:
        st.markdown("#### Upload a requirements document")
        doc_file = st.file_uploader("Upload document (TXT, MD)", type=["txt", "md"])
        
        if doc_file:
            content = doc_file.getvalue().decode("utf-8")
            st.text_area("Document content:", content, height=200)
            if st.button("📄 Process Document", type="primary"):
                _start_pipeline(content, "document")

    # Show input guard results if available
    if user_input and len(user_input.strip()) > 10:
        with st.expander("🛡️ Input Validation", expanded=False):
            try:
                from guardrails.input_guard import validate_input
                result = validate_input(user_input)
                if result.passed:
                    st.success(f"✅ Input validated (Risk: {result.risk_level})")
                else:
                    st.warning(f"⚠️ Issues found (Risk: {result.risk_level})")
                    for issue in result.issues:
                        st.write(f"  - {issue}")
            except Exception:
                pass


def _start_pipeline(text: str, input_type: str):
    """Initialize and run the pipeline."""
    from guardrails.input_guard import validate_input
    guard_result = validate_input(text)
    
    if not guard_result.passed:
        st.error("Input validation failed:")
        for issue in guard_result.issues:
            st.write(f"  - {issue}")
        return

    with st.spinner("Initializing pipeline..."):
        try:
            from orchestration.runner import PipelineRunner
            runner = PipelineRunner()
            st.session_state.runner = runner
            
            # Run full pipeline with auto-approve
            state = runner.run(text, input_type)
            st.session_state.pipeline_state = state
            st.success("✅ Pipeline complete! Navigate to Explorer or Export.")
            st.session_state.current_page = "Explorer"
            st.rerun()
        except Exception as e:
            st.error(f"Pipeline error: {str(e)}")
            import traceback
            st.code(traceback.format_exc())
