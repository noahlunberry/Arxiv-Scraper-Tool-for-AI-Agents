# Step-by-Step Guide: Build & Deploy Your ArXiv Research Agent

Everything below is copy-paste ready. Follow each step in order.

---

## PHASE 1 — Get Your API Key (pick ONE)

### Option A: OpenAI (ChatGPT) — Recommended
1. Go to https://platform.openai.com/api-keys
2. Sign up or log in
3. Click **"Create new secret key"**
4. Copy the key (starts with `sk-`). You'll need it in Phase 3.
5. Note: You need a few dollars of credit. New accounts get free credits; otherwise add $5 at https://platform.openai.com/settings/organization/billing/overview

### Option B: Google (Gemini) — Free tier available
1. Go to https://aistudio.google.com/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key. You'll need it in Phase 3.

---

## PHASE 2 — Set Up the Project on Your Machine

### Step 1: Make sure Python is installed
Open a terminal (or PowerShell on Windows) and run:
```bash
python --version
```
You need **Python 3.10+**. If you don't have it, download from https://www.python.org/downloads/ — check "Add to PATH" during install.

### Step 2: Create the project folder
```bash
mkdir arxiv-research-agent
cd arxiv-research-agent
```

### Step 3: Create a virtual environment
```bash
python -m venv venv
```
Activate it:
```bash
# Windows (PowerShell):
venv\Scripts\Activate.ps1

# Windows (CMD):
venv\Scripts\activate.bat

# Mac/Linux:
source venv/bin/activate
```
You should see `(venv)` in your prompt.

### Step 4: Install dependencies
```bash
pip install requests PyMuPDF
```

### Step 5: Place the project files
Copy ALL these files from the download into your `arxiv-research-agent/` folder:
- `agent.py` — the main agent code
- `requirements.txt` — dependency list
- `.env.example` — API key template
- `.gitignore` — git safety rules
- `run.bat` — Windows one-click runner
- `run.sh` — Linux/Mac one-click runner
- `README.md` — project documentation
- `LICENSE` — MIT license

---

## PHASE 3 — Configure Your API Key

### Step 1: Create your `.env` file
```bash
# Windows:
copy .env.example .env

# Mac/Linux:
cp .env.example .env
```

### Step 2: Edit `.env` and paste your key
Open `.env` in any text editor and replace the placeholder:

If using **OpenAI**:
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
```

If using **Google Gemini**:
```
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Step 3: Load the key into your terminal session

```bash
# Windows (CMD):
set OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx

# Windows (PowerShell):
$env:OPENAI_API_KEY="sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx"

# Mac/Linux:
export OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
```

Replace with `GOOGLE_API_KEY` if using Gemini.

---

## PHASE 4 — Run the Agent

### Option A: Direct Python command
```bash
# Search for papers on a topic, download, and generate ideas
python agent.py "adversarial robustness autonomous driving"

# Process 3 papers instead of 1
python agent.py "large language models" --papers 3

# Use Gemini instead of ChatGPT
python agent.py "diffusion models" --provider google
```

### Option B: One-click batch file (Windows)
```bash
run.bat "transformer attention mechanisms"
```
This automatically creates the venv, installs deps, and runs everything.

### Option C: One-click shell script (Mac/Linux)
```bash
chmod +x run.sh
./run.sh "transformer attention mechanisms"
```

### What happens when you run it:
1. Agent searches arXiv API for your query
2. Downloads the top paper(s) as PDFs into `papers/`
3. Extracts text from each PDF
4. Sends the text to your LLM with a carefully engineered prompt
5. Saves 5 structured research ideas as Markdown into `output/`

---

## PHASE 5 — Push to GitHub

### Step 1: Initialize git
```bash
cd arxiv-research-agent
git init
git add .
git commit -m "feat: initial arxiv research idea generator agent"
```

### Step 2: Create a GitHub repo
1. Go to https://github.com/new
2. Name it `arxiv-research-agent`
3. Set visibility (Public or Private)
4. Do NOT check "Initialize with README" (you already have one)
5. Click **"Create repository"**

### Step 3: Push your code
GitHub will show you the commands. They look like this (replace YOUR_USERNAME):
```bash
git remote add origin https://github.com/YOUR_USERNAME/arxiv-research-agent.git
git branch -M main
git push -u origin main
```

### Step 4: Verify
Visit `https://github.com/YOUR_USERNAME/arxiv-research-agent` — you should see all your files with the README rendered.

**Security check**: Make sure your `.env` file is NOT visible on GitHub (the `.gitignore` should prevent this).

---

## PHASE 6 — Group of 2 Collaboration

Since this is a group project:

### Step 1: Add your partner as a collaborator
1. On your GitHub repo, go to **Settings → Collaborators**
2. Click **"Add people"**
3. Enter your partner's GitHub username
4. They accept the invite from their email

### Step 2: Your partner clones the repo
```bash
git clone https://github.com/YOUR_USERNAME/arxiv-research-agent.git
cd arxiv-research-agent
python -m venv venv
source venv/bin/activate        # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with their own API key
```

### Step 3: Divide the work
Suggested split:
- **Person 1**: Code + agent logic + prompt engineering
- **Person 2**: Testing + README + GitHub setup + presentation/demo

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: No module named 'fitz'` | Run `pip install PyMuPDF` |
| `OPENAI_API_KEY not set` | See Phase 3 — make sure you exported the key |
| `429 Too Many Requests` | You hit the API rate limit. Wait 60 seconds and retry |
| `arXiv returns 0 results` | Try broader search terms (e.g., "neural networks" instead of a super-specific phrase) |
| `SSL/connection errors` | Check your internet connection; arXiv occasionally has downtime |
| `Permission denied` on `run.sh` | Run `chmod +x run.sh` first |

---

## What to Demo

When presenting this project, show:
1. Run the agent live with a query
2. Show the downloaded PDF in `papers/`
3. Open the generated Markdown in `output/` and walk through the 5 ideas
4. Show the prompt engineering techniques in `agent.py` (the `build_research_prompt` function)
5. Show the GitHub repo with commit history
