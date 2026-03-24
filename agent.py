"""
ArXiv Research Idea Generator Agent
====================================
An automated AI agent that:
1. Searches & downloads papers from arXiv using their API
2. Extracts text content from the PDF
3. Generates novel research ideas using an LLM with structured prompt engineering
"""

import os
import sys
import json
import time
import argparse
import requests
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

# ──────────────────────────────────────────────────────────────────────
#  CONFIGURATION
# ──────────────────────────────────────────────────────────────────────

ARXIV_API_URL = "http://export.arxiv.org/api/query"
PAPERS_DIR = Path("papers")
OUTPUT_DIR = Path("output")

# ──────────────────────────────────────────────────────────────────────
#  STEP 1: SEARCH & DOWNLOAD FROM ARXIV
# ──────────────────────────────────────────────────────────────────────

def search_arxiv(query: str, max_results: int = 3) -> list[dict]:
    """Search arXiv API and return paper metadata."""
    # Build a query that ANDs each term across title + abstract
    # e.g. "World Model AI Safety" →
    #   (ti:"World Model" OR abs:"World Model") AND (ti:"AI Safety" OR abs:"AI Safety")
    # For single-word terms, just AND them in title+abstract
    terms = query.strip().split()

    # Try to keep multi-word phrases together if quoted, otherwise AND individual words
    # This gives much better relevance than all:{query}
    term_clauses = []
    for t in terms:
        term_clauses.append(f"(ti:{t} OR abs:{t})")
    search_query = " AND ".join(term_clauses)

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    }

    print(f"\n🔍 Searching arXiv for: '{query}' (top {max_results} results)...")
    resp = requests.get(ARXIV_API_URL, params=params, timeout=30)
    resp.raise_for_status()

    # Parse Atom XML feed
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
    }
    root = ET.fromstring(resp.text)
    entries = root.findall("atom:entry", ns)

    papers = []
    for entry in entries:
        paper_id = entry.find("atom:id", ns).text.strip().split("/abs/")[-1]
        title = " ".join(entry.find("atom:title", ns).text.split())
        summary = " ".join(entry.find("atom:summary", ns).text.split())
        authors = [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)]
        published = entry.find("atom:published", ns).text[:10]

        # Find PDF link
        pdf_url = None
        for link in entry.findall("atom:link", ns):
            if link.attrib.get("title") == "pdf":
                pdf_url = link.attrib["href"]
                break
        if not pdf_url:
            pdf_url = f"https://arxiv.org/pdf/{paper_id}"

        categories_el = entry.findall("arxiv:primary_category", ns)
        category = categories_el[0].attrib.get("term", "unknown") if categories_el else "unknown"

        papers.append({
            "id": paper_id,
            "title": title,
            "authors": authors,
            "summary": summary,
            "published": published,
            "pdf_url": pdf_url,
            "category": category,
        })
        print(f"  📄 [{published}] {title}")

    if not papers:
        print("  ⚠️  No papers found for this query.")
    return papers


def download_pdf(paper: dict) -> Path:
    """Download a paper's PDF from arXiv."""
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)

    safe_id = paper["id"].replace("/", "_")
    filepath = PAPERS_DIR / f"{safe_id}.pdf"

    if filepath.exists():
        print(f"  ✅ Already downloaded: {filepath}")
        return filepath

    print(f"  ⬇️  Downloading PDF for: {paper['title'][:60]}...")
    resp = requests.get(paper["pdf_url"], timeout=60)
    resp.raise_for_status()
    filepath.write_bytes(resp.content)
    print(f"  ✅ Saved to: {filepath}")
    return filepath


# ──────────────────────────────────────────────────────────────────────
#  STEP 2: EXTRACT TEXT FROM PDF
# ──────────────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract text from PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        print("❌ PyMuPDF not installed. Run: pip install PyMuPDF")
        sys.exit(1)

    doc = fitz.open(str(pdf_path))
    text_parts = []
    for page_num, page in enumerate(doc):
        text_parts.append(page.get_text())

    full_text = "\n".join(text_parts)
    doc.close()

    # Truncate to ~12,000 words to stay within LLM context limits
    words = full_text.split()
    if len(words) > 12000:
        full_text = " ".join(words[:12000]) + "\n\n[... truncated for context limit ...]"

    print(f"  📝 Extracted {len(words)} words from {pdf_path.name}")
    return full_text


# ──────────────────────────────────────────────────────────────────────
#  STEP 3: GENERATE RESEARCH IDEAS WITH PROMPT ENGINEERING
# ──────────────────────────────────────────────────────────────────────

def build_research_prompt(paper: dict, paper_text: str) -> str:
    """
    Construct a carefully engineered prompt using multiple prompt engineering
    techniques:
      - Role prompting (persona assignment)
      - Structured output formatting (numbered + categorized)
      - Chain-of-thought reasoning (step-by-step analysis)
      - Few-shot examples (example idea format)
      - Constraints & guardrails (novelty, feasibility, specificity)
    """
    prompt = f"""
<role>
You are a senior research scientist with 15+ years of experience in AI/ML,
computer science, and interdisciplinary research. You have published 50+ papers
at top-tier venues (NeurIPS, ICML, CVPR, ACL). You are known for identifying
high-impact research directions early.
</role>

<task>
Analyze the following arXiv paper and generate 5 novel, actionable research
ideas that build on, extend, or challenge the work presented. Each idea should
be specific enough that a PhD student could turn it into a concrete project.
</task>

<paper_metadata>
Title: {paper['title']}
Authors: {', '.join(paper['authors'])}
Published: {paper['published']}
Category: {paper['category']}
Abstract: {paper['summary']}
</paper_metadata>

<paper_content>
{paper_text[:15000]}
</paper_content>

<analysis_instructions>
Before generating ideas, perform the following chain-of-thought analysis:

STEP 1 — Core Contribution: What is the paper's main contribution? What problem
does it solve?

STEP 2 — Methodology: What methods/techniques does it use? What are the key
design choices?

STEP 3 — Limitations: What are the paper's limitations, acknowledged or not?
What assumptions does it make?

STEP 4 — Gaps: What questions does this paper leave unanswered? What follow-up
work is implied but not addressed?

STEP 5 — Cross-Domain Potential: Could the ideas be applied to other domains
or combined with other recent advances?
</analysis_instructions>

<output_format>
For EACH of the 5 research ideas, provide the following structure:

### Idea [N]: [Concise Title]

**Category**: [One of: Extension | Alternative Approach | Application | Theoretical | Cross-Domain]

**Motivation**: 2-3 sentences on why this matters and what gap it fills.

**Approach**: 3-5 sentences describing the concrete methodology — what you would
build, what experiments you'd run, what data you'd use.

**Expected Impact**: 1-2 sentences on the potential significance if successful.

**Feasibility**: [Low | Medium | High] with a brief justification.

**Relevant Venues**: List 2-3 target conferences or journals.
</output_format>

<constraints>
- Ideas must be NOVEL — not simply "do the same thing on a different dataset"
- Ideas must be SPECIFIC — include concrete methods, datasets, or benchmarks
- Ideas must be FEASIBLE — achievable within 6-12 months by a small team
- At least one idea should CHALLENGE an assumption made by the paper
- At least one idea should be CROSS-DOMAIN (apply the work to a new field)
- Do NOT suggest vague directions like "explore more" or "improve performance"
</constraints>

<example_format>
### Idea 1: Adversarial Robustness of [Method] Under Distribution Shift

**Category**: Extension

**Motivation**: The paper evaluates on i.i.d. benchmarks but real deployments face
distribution shift. Understanding robustness under shift is critical for adoption.

**Approach**: Construct corrupted variants of the evaluation benchmarks using
standard corruption sets (e.g., ImageNet-C style). Measure degradation curves
across severity levels. Compare against 3 baseline methods. Propose a lightweight
adaptation module trained on synthetic corruptions.

**Expected Impact**: First systematic study of [method]'s robustness properties,
with a practical mitigation strategy.

**Feasibility**: High — uses existing benchmarks and requires moderate compute.

**Relevant Venues**: ICML, NeurIPS, ICLR
</example_format>

Now generate 5 research ideas following this exact structure.
"""
    return prompt


def call_llm(prompt: str, provider: str = "openai") -> str:
    """
    Call the configured LLM provider.
    Supports: 'openai' (ChatGPT) or 'google' (Gemini)
    """
    if provider == "openai":
        return _call_openai(prompt)
    elif provider == "google":
        return _call_google(prompt)
    else:
        raise ValueError(f"Unknown provider: {provider}. Use 'openai' or 'google'.")


def _call_openai(prompt: str) -> str:
    """Call OpenAI's ChatGPT API."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY environment variable not set.")
        print("   Set it with: export OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)

    print("  🤖 Calling OpenAI GPT-4o-mini...")
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a world-class research scientist. You produce "
                        "detailed, specific, and actionable research ideas. "
                        "You always follow the output format exactly as specified."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.8,
            "max_tokens": 4000,
        },
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def _call_google(prompt: str) -> str:
    """Call Google's Gemini API."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY environment variable not set.")
        print("   Set it with: export GOOGLE_API_KEY=your-key-here")
        sys.exit(1)

    print("  🤖 Calling Google Gemini 2.5 Flash...")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    resp = requests.post(
        url,
        headers={"Content-Type": "application/json"},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.8,
                "maxOutputTokens": 4000,
            },
        },
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


# ──────────────────────────────────────────────────────────────────────
#  STEP 4: SAVE & REPORT RESULTS
# ──────────────────────────────────────────────────────────────────────

def save_results(paper: dict, ideas_text: str) -> Path:
    """Save generated ideas to a markdown file."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    safe_id = paper["id"].replace("/", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"ideas_{safe_id}_{timestamp}.md"
    filepath = OUTPUT_DIR / filename

    content = f"""# Research Ideas Generated from arXiv Paper

## Source Paper
- **Title**: {paper['title']}
- **Authors**: {', '.join(paper['authors'])}
- **arXiv ID**: {paper['id']}
- **Published**: {paper['published']}
- **Category**: {paper['category']}
- **PDF**: {paper['pdf_url']}

## Abstract
{paper['summary']}

---

## Generated Research Ideas

{ideas_text}

---

*Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} by ArXiv Research Agent*
"""
    filepath.write_text(content, encoding="utf-8")
    print(f"\n📁 Ideas saved to: {filepath}")
    return filepath


# ──────────────────────────────────────────────────────────────────────
#  MAIN AGENT PIPELINE
# ──────────────────────────────────────────────────────────────────────

def run_agent(query: str, max_papers: int = 1, provider: str = "openai"):
    """Execute the full agent pipeline."""
    print("=" * 65)
    print("  🧪 ArXiv Research Idea Generator Agent")
    print("=" * 65)
    print(f"  Query    : {query}")
    print(f"  Papers   : {max_papers}")
    print(f"  Provider : {provider}")
    print("=" * 65)

    # Step 1: Search arXiv
    papers = search_arxiv(query, max_results=max_papers)
    if not papers:
        print("\n❌ No papers found. Try a different query.")
        return

    all_output_files = []

    for i, paper in enumerate(papers):
        print(f"\n{'─' * 50}")
        print(f"  Processing paper {i + 1}/{len(papers)}")
        print(f"  {paper['title'][:60]}...")
        print(f"{'─' * 50}")

        # Step 2: Download PDF
        pdf_path = download_pdf(paper)

        # Step 3: Extract text
        paper_text = extract_text_from_pdf(pdf_path)

        # Step 4: Build prompt & call LLM
        prompt = build_research_prompt(paper, paper_text)
        ideas_text = call_llm(prompt, provider=provider)

        # Step 5: Save results
        output_file = save_results(paper, ideas_text)
        all_output_files.append(output_file)

        # Be polite to arXiv's API
        if i < len(papers) - 1:
            print("  ⏳ Waiting 3s before next paper (arXiv rate limit)...")
            time.sleep(3)

    # Summary
    print(f"\n{'=' * 65}")
    print(f"  ✅ DONE — Generated ideas for {len(all_output_files)} paper(s)")
    print(f"{'=' * 65}")
    for f in all_output_files:
        print(f"  📄 {f}")
    print()


# ──────────────────────────────────────────────────────────────────────
#  CLI ENTRY POINT
# ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="🧪 ArXiv Research Idea Generator Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python agent.py "transformer attention mechanisms"
  python agent.py "diffusion models" --papers 3 --provider google
  python agent.py "reinforcement learning robotics" --provider openai
        """,
    )
    parser.add_argument(
        "query",
        type=str,
        help="Search query for arXiv (e.g., 'adversarial robustness autonomous driving')",
    )
    parser.add_argument(
        "--papers",
        type=int,
        default=1,
        help="Number of papers to process (default: 1)",
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["openai", "google"],
        default="openai",
        help="LLM provider: 'openai' for ChatGPT, 'google' for Gemini (default: openai)",
    )

    args = parser.parse_args()
    run_agent(args.query, max_papers=args.papers, provider=args.provider)


if __name__ == "__main__":
    main()
