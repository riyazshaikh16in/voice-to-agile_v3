"""
Page 2: Pipeline - Agent progress visualization + human approval gates.
"""
import streamlit as st


PIPELINE_STAGES = [
    ("intake", "Agent 1: Intake", "Extract ProblemBrief from input"),
    ("rag_retrieval", "Agent 2: RAG Retrieval", "Enrich with knowledge base context"),
    ("elicitation", "Agent 3: Elicitation", "Generate clarification questions"),
    ("gate_1", "Gate 1: Review Questions", "Human approval gate"),
    ("skeleton", "Agent 4: Skeleton", "Generate backlog structure"),
    ("gate_2", "Gate 2: Review Skeleton", "Human approval gate"),
    ("expansion", "Agent 5: Expansion", "Expand stories with AC + tests"),
    ("gate_3", "Gate 3: Review Stories", "Human approval gate"),
    ("compliance", "Agent 6: Compliance", "Map to compliance controls"),
    ("dependencies", "Agent 7: Dependencies", "Build dependency graph"),
]


def render():
    st.title("⚙️ Pipeline Progress")
    
    state = st.session_state.get("pipeline_state")
    
    if not state:
        st.info("No pipeline run yet. Go to **Input** page to start.")
        return

    current_stage = state.get("current_stage", "unknown")
    timings = state.get("stage_timings", {})
    errors = state.get("errors", [])

    # Progress bar
    completed_stages = list(timings.keys())
    total_stages = len(PIPELINE_STAGES)
    progress = len(completed_stages) / total_stages
    st.progress(progress, text=f"Pipeline Progress: {int(progress * 100)}%")

    # Stage display
    st.markdown("### Pipeline Stages")
    for stage_key, stage_name, stage_desc in PIPELINE_STAGES:
        duration = timings.get(stage_key, None)
        
        if duration is not None:
            icon = "✅"
            status = f"Complete ({duration:.1f}s)"
            color = "green"
        elif stage_key == current_stage:
            icon = "🔄"
            status = "In Progress"
            color = "blue"
        else:
            icon = "⏳"
            status = "Pending"
            color = "gray"

        col1, col2, col3 = st.columns([0.5, 3, 2])
        with col1:
            st.write(icon)
        with col2:
            st.write(f"**{stage_name}**")
            st.caption(stage_desc)
        with col3:
            if color == "green":
                st.success(status)
            elif color == "blue":
                st.info(status)
            else:
                st.write(status)

    # Summary stats
    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_time = sum(timings.values())
        st.metric("Total Time", f"{total_time:.1f}s")
    with col2:
        pb = state.get("problem_brief")
        st.metric("Entities", len(pb.business_entities) if pb else 0)
    with col3:
        skeleton = state.get("backlog_skeleton")
        st.metric("Stories", skeleton.total_stories if skeleton else 0)
    with col4:
        st.metric("Errors", len(errors))

    # Errors display
    if errors:
        with st.expander("🚨 Errors", expanded=True):
            for err in errors:
                st.error(err)

    # Warnings
    warnings = state.get("warnings", [])
    if warnings:
        with st.expander("⚠️ Warnings"):
            for warn in warnings:
                st.warning(warn)
