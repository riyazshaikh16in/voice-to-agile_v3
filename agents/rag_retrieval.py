"""
Agent 2: RAG Retrieval - Enrich state with knowledge base context.
"""
import time
from typing import Dict, Any
from models.state import AgentState, update_stage, log_error, log_warning
from models.schemas import EnrichedContext, RetrievedChunk


def run(state: AgentState) -> AgentState:
    """Agent 2: Retrieve relevant context from knowledge base."""
    start_time = time.time()
    state = update_stage(state, "rag_retrieval")

    problem_brief = state.get("problem_brief")
    if not problem_brief:
        state = log_error(state, "Agent 2: No problem brief found")
        return state

    try:
        # Build search queries from problem brief
        queries = []
        queries.append(f"{problem_brief.domain_name} requirements")
        for area in problem_brief.functional_areas[:3]:
            queries.append(f"{area} user stories")
        for hint in problem_brief.compliance_hints:
            queries.append(f"{hint} compliance controls")

        # Try to import RAG store
        all_chunks = []
        try:
            from rag.embeddings import RAGStore
            store = RAGStore()
            
            if store.collection.count() > 0:
                for query in queries:
                    results = store.retrieve(query, top_k=3)
                    for r in results:
                        chunk = RetrievedChunk(
                            content=r["content"],
                            source=r["source"],
                            relevance_score=r["relevance_score"],
                            chunk_index=r.get("chunk_index", 0)
                        )
                        all_chunks.append(chunk)
            else:
                state = log_warning(state, "Agent 2: RAG store empty, using fallback context")
                all_chunks = _get_fallback_chunks(problem_brief)
        except ImportError:
            state = log_warning(state, "Agent 2: RAG store not available, using fallback")
            all_chunks = _get_fallback_chunks(problem_brief)

        # Deduplicate chunks by content
        seen = set()
        unique_chunks = []
        for chunk in all_chunks:
            key = chunk.content[:100]
            if key not in seen:
                seen.add(key)
                unique_chunks.append(chunk)

        # Sort by relevance
        unique_chunks.sort(key=lambda c: c.relevance_score, reverse=True)
        top_chunks = unique_chunks[:10]

        # Detect domain patterns
        domain_patterns = _extract_patterns(top_chunks, problem_brief)

        # Create enriched context
        enriched = EnrichedContext(
            problem_brief=problem_brief,
            retrieved_chunks=top_chunks,
            domain_patterns=domain_patterns
        )

        state["retrieved_chunks"] = [c.model_dump() for c in top_chunks]
        state["enriched_context"] = enriched

    except Exception as e:
        state = log_error(state, f"Agent 2 error: {str(e)}")

    duration = time.time() - start_time
    if "stage_timings" not in state:
        state["stage_timings"] = {}
    state["stage_timings"]["rag_retrieval"] = duration
    return state


def _get_fallback_chunks(problem_brief) -> list:
    """Provide fallback context when RAG store is unavailable."""
    chunks = []
    for hint in problem_brief.compliance_hints:
        if hint.upper() == "HIPAA":
            chunks.append(RetrievedChunk(
                content="HIPAA Security Rule requires: Access Control (164.312(a)), Audit Controls (164.312(b)), Integrity (164.312(c)), Transmission Security (164.312(e)). Covered entities must implement technical safeguards.",
                source="fallback_hipaa", relevance_score=0.8, chunk_index=0
            ))
        elif hint.upper() == "SOC2":
            chunks.append(RetrievedChunk(
                content="SOC2 Trust Service Criteria: CC6.1 Logical Access, CC6.6 System Boundaries, CC7.1 Detect Changes, CC7.2 Monitor Components, CC8.1 Change Management.",
                source="fallback_soc2", relevance_score=0.8, chunk_index=0
            ))
        elif hint.upper() == "GDPR":
            chunks.append(RetrievedChunk(
                content="GDPR key articles: Art.5 Principles, Art.6 Lawful Basis, Art.7 Consent, Art.25 Data Protection by Design, Art.32 Security of Processing, Art.33 Breach Notification.",
                source="fallback_gdpr", relevance_score=0.8, chunk_index=0
            ))
    # Always add agile practices
    chunks.append(RetrievedChunk(
        content="INVEST criteria for user stories: Independent, Negotiable, Valuable, Estimable, Small, Testable. Use Given-When-Then for acceptance criteria. Apply MoSCoW prioritization.",
        source="fallback_agile", relevance_score=0.7, chunk_index=0
    ))
    return chunks


def _extract_patterns(chunks, problem_brief) -> list:
    """Extract domain-relevant patterns from retrieved chunks."""
    patterns = []
    all_text = " ".join(c.content.lower() for c in chunks)
    
    if "hipaa" in all_text or "HIPAA" in " ".join(problem_brief.compliance_hints):
        patterns.append("healthcare-compliance")
    if "invest" in all_text:
        patterns.append("invest-criteria")
    if "given" in all_text and "when" in all_text:
        patterns.append("given-when-then")
    if "soc2" in all_text or "SOC2" in " ".join(problem_brief.compliance_hints):
        patterns.append("security-controls")
    if "gdpr" in all_text:
        patterns.append("data-protection")
    return patterns


__all__ = ["run"]
