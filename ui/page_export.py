"""
Page 4: Export - Download backlog as XLSX (RTM) or JSON.
"""
import streamlit as st
import json
import os
from datetime import datetime


def render():
    st.title("📥 Export Backlog")
    
    state = st.session_state.get("pipeline_state")
    if not state:
        st.info("No pipeline run yet. Go to **Input** page to start.")
        return

    skeleton = state.get("backlog_skeleton")
    if not skeleton:
        st.warning("No backlog data to export. Run the pipeline first.")
        return

    # Summary
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Modules", len(skeleton.modules))
    with col2:
        st.metric("Stories", skeleton.total_stories)
    with col3:
        st.metric("Compliance Mappings", len(state.get("compliance_mappings", [])))

    st.divider()

    # Export options
    col_xlsx, col_json = st.columns(2)

    with col_xlsx:
        st.markdown("### 📊 Excel Export (RTM)")
        st.caption("Requirements Traceability Matrix with multiple sheets")
        if st.button("Generate Excel", type="primary", use_container_width=True):
            with st.spinner("Generating Excel file..."):
                try:
                    from export.xlsx_export import export_backlog_to_xlsx
                    os.makedirs("data", exist_ok=True)
                    output_path = export_backlog_to_xlsx(state)
                    
                    with open(output_path, "rb") as f:
                        st.download_button(
                            label="⬇️ Download Excel",
                            data=f.read(),
                            file_name=f"voice_to_agile_backlog_{datetime.now().strftime('%Y%m%d')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    st.success("Excel file generated!")
                except Exception as e:
                    st.error(f"Export failed: {e}")

    with col_json:
        st.markdown("### 📋 JSON Export")
        st.caption("Complete pipeline state as JSON")
        
        # Build serializable state
        export_data = _build_export_json(state)
        json_str = json.dumps(export_data, indent=2, default=str)
        
        st.download_button(
            label="⬇️ Download JSON",
            data=json_str,
            file_name=f"voice_to_agile_backlog_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            use_container_width=True
        )

    # Preview
    with st.expander("👁️ Preview Export Data", expanded=False):
        st.json(export_data)


def _build_export_json(state) -> dict:
    """Build a clean, serializable export dictionary."""
    export = {
        "metadata": {
            "session_id": state.get("session_id", ""),
            "exported_at": datetime.now().isoformat(),
            "pipeline_version": "1.0",
            "schema_version": state.get("schema_version", "1.0"),
        },
        "problem_brief": None,
        "backlog": {"modules": [], "total_stories": 0},
        "expanded_stories": [],
        "compliance_mappings": [],
        "dependency_graph": None,
        "timings": state.get("stage_timings", {}),
    }

    pb = state.get("problem_brief")
    if pb and hasattr(pb, 'model_dump'):
        export["problem_brief"] = pb.model_dump()

    skeleton = state.get("backlog_skeleton")
    if skeleton and hasattr(skeleton, 'model_dump'):
        export["backlog"] = skeleton.model_dump()

    for es in state.get("expanded_stories", []):
        if hasattr(es, 'model_dump'):
            export["expanded_stories"].append(es.model_dump())

    for m in state.get("compliance_mappings", []):
        if hasattr(m, 'model_dump'):
            export["compliance_mappings"].append(m.model_dump())

    dep = state.get("dependency_graph")
    if dep and hasattr(dep, 'model_dump'):
        export["dependency_graph"] = dep.model_dump()

    return export
