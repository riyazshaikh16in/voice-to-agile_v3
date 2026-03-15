"""
Pre-deployment Validation for Voice-to-Agile MVP.
Run: python validate.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CHECKS = []
PASSED = 0
FAILED = 0


def check(name, condition, detail=""):
    global PASSED, FAILED
    if condition:
        print(f"  ✅ {name}")
        PASSED += 1
    else:
        print(f"  ❌ {name} - {detail}")
        FAILED += 1


def main():
    global PASSED, FAILED
    print("=" * 60)
    print("VOICE-TO-AGILE MVP VALIDATION")
    print("=" * 60)

    # 1. Package imports
    print("\n📦 Package Imports:")
    try:
        import streamlit; check("Streamlit", True)
    except: check("Streamlit", False, "pip install streamlit==1.40.0")
    try:
        import langchain; check("LangChain", True)
    except: check("LangChain", False, "pip install langchain==0.3.0")
    try:
        import langgraph; check("LangGraph", True)
    except: check("LangGraph", False, "pip install langgraph==0.2.0")
    try:
        import chromadb; check("ChromaDB", True)
    except: check("ChromaDB", False, "pip install chromadb==0.5.0")
    try:
        import pydantic; check("Pydantic", True)
    except: check("Pydantic", False, "pip install pydantic==2.8.0")
    try:
        import openpyxl; check("openpyxl", True)
    except: check("openpyxl", False, "pip install openpyxl==3.1.2")

    # 2. Module imports
    print("\n📁 Module Imports:")
    try:
        from models.schemas import ProblemBrief, BacklogSkeleton, ExpandedStory
        check("models.schemas", True)
    except Exception as e: check("models.schemas", False, str(e))
    try:
        from models.state import AgentState, create_initial_state
        check("models.state", True)
    except Exception as e: check("models.state", False, str(e))
    try:
        from database.db import DatabaseManager
        check("database.db", True)
    except Exception as e: check("database.db", False, str(e))
    try:
        from orchestration.runner import PipelineRunner
        check("orchestration.runner", True)
    except Exception as e: check("orchestration.runner", False, str(e))
    try:
        from guardrails.input_guard import validate_input
        check("guardrails.input_guard", True)
    except Exception as e: check("guardrails.input_guard", False, str(e))
    try:
        from export.xlsx_export import export_backlog_to_xlsx
        check("export.xlsx_export", True)
    except Exception as e: check("export.xlsx_export", False, str(e))

    # 3. Configuration
    print("\n⚙️ Configuration:")
    from config.settings import validate_config
    config = validate_config()
    check("OPENAI_API_KEY", config["openai_configured"], "Set in .env file")
    check("Knowledge base dir", config["knowledge_base_exists"])

    # 4. Knowledge base files
    print("\n📚 Knowledge Base:")
    kb_path = "data/knowledge_base"
    expected_files = ["agile_practices.md", "hipaa_controls.md", "soc2_controls.md",
                      "gdpr_articles.md", "iso27001_controls.md"]
    for f in expected_files:
        check(f, os.path.exists(os.path.join(kb_path, f)), "File missing")

    # 5. Database
    print("\n🗄️ Database:")
    try:
        db = DatabaseManager(":memory:")
        db.init_db()
        check("Schema creation", True)
        db.close()
    except Exception as e:
        check("Schema creation", False, str(e))

    # Summary
    print("\n" + "=" * 60)
    total = PASSED + FAILED
    print(f"Results: {PASSED}/{total} passed, {FAILED} failed")
    if FAILED == 0:
        print("🎉 ALL CHECKS PASSED! Ready to deploy.")
    else:
        print("⚠️ Some checks failed. Fix issues before deploying.")
    print("=" * 60)
    return FAILED == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
