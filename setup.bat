@echo off
echo ============================================
echo   Voice-to-Agile MVP - Windows Setup
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Install Python 3.11.x from python.org
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

echo [2/5] Installing dependencies...
pip install -r requirements.txt

echo [3/5] Setting up environment...
if not exist .env (
    copy .env.example .env
    echo IMPORTANT: Edit .env and add your OPENAI_API_KEY
)

echo [4/5] Initializing knowledge base...
python -c "from rag.embeddings import RAGStore; s = RAGStore(); r = s.ingest(clear_existing=True); print('RAG Store:', r.get('status', 'done'))"

echo [5/5] Running validation...
python validate.py

echo.
echo ============================================
echo   Setup complete! Run with:
echo   streamlit run ui/app.py
echo ============================================
pause
