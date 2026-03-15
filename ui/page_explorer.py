"""
Page 3: Explorer - Backlog tree view with expandable details.
"""
import streamlit as st
import json


def render():
    st.title("📊 Backlog Explorer")
    
    state = st.session_state.get("pipeline_state")
    if not state:
        st.info("No pipeline run yet. Go to **Input** page to start.")
        return

    tab_backlog, tab_compliance, tab_deps, tab_raw = st.tabs([
        "📋 Backlog", "🛡️ Compliance", "🔗 Dependencies", "📦 Raw State"
    ])

    with tab_backlog:
        _render_backlog(state)

    with tab_compliance:
        _render_compliance(state)

    with tab_deps:
        _render_dependencies(state)

    with tab_raw:
        _render_raw_state(state)


def _render_backlog(state):
    """Render the backlog tree view."""
    skeleton = state.get("backlog_skeleton")
    expanded_stories = state.get("expanded_stories", [])
    
    if not skeleton:
        st.warning("No backlog skeleton generated yet.")
        return

    # Build expanded story lookup
    expanded_map = {}
    for es in expanded_stories:
        if hasattr(es, 'story_stub'):
            expanded_map[es.story_stub.story_id] = es

    st.markdown(f"**Total Stories: {skeleton.total_stories}**")
    
    for module in skeleton.modules:
        with st.expander(f"📦 {module.module_id}: {module.name}", expanded=True):
            st.caption(module.description)
            
            for epic in module.epics:
                st.markdown(f"**🎯 {epic.epic_id}: {epic.title}**")
                st.caption(epic.description)
                
                for story in epic.stories:
                    es = expanded_map.get(story.story_id)
                    priority_emoji = {"must-have": "🔴", "should-have": "🟡", 
                                      "could-have": "🟢", "wont-have": "⚪"}.get(
                                          getattr(es, 'priority', 'should-have') if es else 'should-have', "🟡")
                    
                    with st.container():
                        st.markdown(f"{priority_emoji} **{story.story_id}: {story.title}**")
                        st.markdown(f"*As a* {story.as_a}, *I want* {story.i_want}, *so that* {story.so_that}")
                        
                        if es:
                            if es.full_description:
                                st.markdown(f"📝 {es.full_description[:300]}...")
                            
                            # Acceptance Criteria
                            if es.acceptance_criteria:
                                st.markdown("**Acceptance Criteria:**")
                                for ac in es.acceptance_criteria:
                                    st.markdown(f"  - **{ac.ac_id}**: Given {ac.given} | When {ac.when} | Then {ac.then}")
                            
                            # Test Scenarios
                            if es.test_scenarios:
                                st.markdown("**Test Scenarios:**")
                                for ts in es.test_scenarios:
                                    st.markdown(f"  - **{ts.test_id}** ({ts.type}): {ts.name}")
                        
                        st.divider()


def _render_compliance(state):
    """Render compliance mappings."""
    mappings = state.get("compliance_mappings", [])
    
    if not mappings:
        st.warning("No compliance mappings generated yet.")
        return

    st.markdown(f"**Total Mappings: {len(mappings)}**")
    
    # Group by framework
    frameworks = {}
    for m in mappings:
        fw = m.framework if hasattr(m, 'framework') else m.get('framework', 'Unknown')
        frameworks.setdefault(fw, []).append(m)

    for fw, fw_mappings in frameworks.items():
        with st.expander(f"🛡️ {fw} ({len(fw_mappings)} controls)", expanded=True):
            for m in fw_mappings:
                control_id = m.control_id if hasattr(m, 'control_id') else m.get('control_id', '')
                control_name = getattr(m, 'control_name', '') if hasattr(m, 'control_name') else m.get('control_name', '')
                coverage = getattr(m, 'coverage_level', 'partial') if hasattr(m, 'coverage_level') else m.get('coverage_level', 'partial')
                linked = m.linked_story_ids if hasattr(m, 'linked_story_ids') else m.get('linked_story_ids', [])
                
                coverage_emoji = {"full": "🟢", "partial": "🟡", "planned": "🔵"}.get(coverage, "⚪")
                st.markdown(f"{coverage_emoji} **{control_id}** - {control_name}")
                st.caption(f"Coverage: {coverage} | Stories: {', '.join(linked)}")


def _render_dependencies(state):
    """Render dependency graph."""
    dep_graph = state.get("dependency_graph")
    
    if not dep_graph:
        st.warning("No dependency graph generated yet.")
        return

    st.markdown(f"**Edges: {len(dep_graph.edges)}** | **Critical Path: {len(dep_graph.critical_path)} items**")
    
    if dep_graph.critical_path:
        st.markdown("**🔴 Critical Path:**")
        st.markdown(" → ".join(dep_graph.critical_path))

    st.markdown("**Dependency Edges:**")
    for edge in dep_graph.edges:
        type_emoji = {"requires": "➡️", "blocks": "🚫", "related_to": "🔗"}.get(edge.dependency_type, "↔️")
        st.markdown(f"{type_emoji} {edge.from_id} → {edge.to_id} ({edge.dependency_type}): {edge.description}")


def _render_raw_state(state):
    """Render raw state for debugging."""
    st.markdown("**Raw Pipeline State (JSON)**")
    
    # Build a serializable version
    display_state = {}
    for key, val in state.items():
        try:
            if hasattr(val, 'model_dump'):
                display_state[key] = val.model_dump()
            elif isinstance(val, list) and val and hasattr(val[0], 'model_dump'):
                display_state[key] = [v.model_dump() for v in val]
            else:
                json.dumps(val)  # Test serializability
                display_state[key] = val
        except (TypeError, ValueError):
            display_state[key] = str(val)
    
    st.json(display_state)
