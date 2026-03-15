"""
Evaluation Report Generator for Voice-to-Agile MVP.
"""
import json
from typing import Dict, List, Any
from datetime import datetime

def generate_report(session_id: str, eval_results: List[Dict] = None, 
                    rag_metrics: Dict = None, guard_results: Dict = None) -> Dict:
    """Generate a comprehensive evaluation report."""
    report = {
        "session_id": session_id,
        "generated_at": datetime.now().isoformat(),
        "evaluation_summary": {},
        "rag_quality": rag_metrics or {},
        "guardrail_results": guard_results or {},
        "recommendations": []
    }
    if eval_results:
        avg_scores = {}
        for result in eval_results:
            for key, val in result.items():
                if isinstance(val, (int, float)):
                    avg_scores.setdefault(key, []).append(val)
        report["evaluation_summary"] = {k: sum(v)/len(v) for k, v in avg_scores.items()}
    return report

def print_report(report: Dict):
    """Print a formatted report to console."""
    print("=" * 60)
    print(f"EVALUATION REPORT - Session: {report.get('session_id', 'N/A')}")
    print(f"Generated: {report.get('generated_at', 'N/A')}")
    print("=" * 60)
    if report.get("evaluation_summary"):
        print("\nLLM-as-Judge Scores:")
        for metric, score in report["evaluation_summary"].items():
            print(f"  {metric}: {score:.2f}/5.0")
    if report.get("rag_quality"):
        print("\nRAG Quality:")
        for metric, score in report["rag_quality"].items():
            print(f"  {metric}: {score:.2f}")
    print("=" * 60)

__all__ = ["generate_report", "print_report"]
