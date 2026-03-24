#!/usr/bin/env bash
# ============================================================
#  ArXiv Research Idea Generator — One-Shot Runner (Linux/Mac)
#  Usage:  ./run.sh "your search query"
#          ./run.sh "diffusion models" 3 google
# ============================================================

set -e

# --- Check Python ---
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 not found. Install it first."
    exit 1
fi

# --- Create venv if needed ---
if [ ! -d "venv" ]; then
    echo "[SETUP] Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "[SETUP] Installing dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# --- Load .env if it exists ---
if [ -f ".env" ]; then
    set -a
    source .env
    set +a
fi

# --- Parse arguments ---
QUERY="${1:-}"
PAPERS="${2:-1}"
PROVIDER="${3:-openai}"

if [ -z "$QUERY" ]; then
    read -p "Enter your arXiv search query: " QUERY
fi

# --- Run ---
echo ""
echo "============================================================"
echo "  Running ArXiv Research Agent"
echo "  Query   : $QUERY"
echo "  Papers  : $PAPERS"
echo "  Provider: $PROVIDER"
echo "============================================================"
echo ""

python3 agent.py "$QUERY" --papers "$PAPERS" --provider "$PROVIDER"

echo ""
echo "Done! Check the 'output' folder for your generated research ideas."
