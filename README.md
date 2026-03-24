# 🧪 ArXiv Research Idea Generator Agent

An automated AI agent that downloads papers from [arXiv.org](https://arxiv.org) and generates novel research ideas using LLMs (ChatGPT or Gemini) with structured prompt engineering.

## How It Works

```
┌─────────────┐     ┌──────────────┐     ┌───────────────┐     ┌────────────────┐
│ Search arXiv │ ──> │ Download PDF │ ──> │ Extract Text  │ ──> │ Generate Ideas │
│   (API)      │     │   (HTTP)     │     │  (PyMuPDF)    │     │ (GPT / Gemini) │
└─────────────┘     └──────────────┘     └───────────────┘     └────────────────┘
                                                                       │
                                                                       ▼
                                                              ┌────────────────┐
                                                              │ Save Markdown  │
                                                              │   (output/)    │
                                                              └────────────────┘
```

## Prompt Engineering Techniques Used

| Technique | Where | Purpose |
|-----------|-------|---------|
| **Role Prompting** | `<role>` block | Gives the LLM a senior researcher persona |
| **Chain-of-Thought** | `<analysis_instructions>` | Forces step-by-step paper analysis before idea generation |
| **Structured Output** | `<output_format>` | Each idea has Category, Motivation, Approach, Impact, Feasibility |
| **Few-Shot Example** | `<example_format>` | Shows exactly what a good idea looks like |
| **Constraints** | `<constraints>` | Prevents generic/vague suggestions, enforces novelty & diversity |
| **XML Delimiters** | All prompt sections | Clean separation of instructions, context, and format |

## Quick Start

### Prerequisites
- Python 3.10+
- An API key for **one** of:
  - [OpenAI](https://platform.openai.com/api-keys) (for ChatGPT)
  - [Google AI Studio](https://aistudio.google.com/apikey) (for Gemini)

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/arxiv-research-agent.git
cd arxiv-research-agent

# 2. Create virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your API key
cp .env.example .env
# Edit .env and paste your key
```

### Run

```bash
# Basic usage (uses OpenAI by default)
python agent.py "transformer attention mechanisms"

# Process 3 papers using Gemini
python agent.py "diffusion models image generation" --papers 3 --provider google

# One-shot with the batch file (Windows)
run.bat "reinforcement learning robotics"

# One-shot with shell script (Mac/Linux)
chmod +x run.sh
./run.sh "reinforcement learning robotics"
```

### Output

Generated ideas are saved as Markdown files in the `output/` folder:

```
output/
  ideas_2403.12345_20260323_143022.md
```

Each file contains the paper metadata, abstract, and 5 structured research ideas.

## Project Structure

```
arxiv-research-agent/
├── agent.py            # Main agent (search, download, extract, generate)
├── requirements.txt    # Python dependencies
├── .env.example        # Template for API keys
├── .gitignore          # Keeps secrets & downloads out of git
├── run.bat             # Windows one-click runner
├── run.sh              # Linux/Mac one-click runner
├── README.md           # This file
├── papers/             # Downloaded PDFs (git-ignored)
└── output/             # Generated research ideas (git-ignored)
```

## Configuration

| Env Variable | Provider | How to Get |
|-------------|----------|------------|
| `OPENAI_API_KEY` | OpenAI (ChatGPT) | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) |
| `GOOGLE_API_KEY` | Google (Gemini) | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |

## License

MIT
