# Beyond Accuracy: The Evaluation Challenge in AI Analytics

A 3-hour workshop on evaluating AI-powered analytics systems, with primary focus on Text2SQL. The evaluation framework taught is applicable to RAG-based BI and conversational analytics as well.

## Workshop Overview

Your AI analytics system could be confidently wrong a significant portion of the time. Traditional BI has clear metrics—accuracy, latency, query performance. But AI-powered analytics systems are being deployed without proper evaluation frameworks, leading to hallucinations, incorrect insights, and business decisions based on wrong data.

This workshop teaches a practical **4-layer evaluation framework** to build trustworthy AI analytics systems.

## Prerequisites

- Basic understanding of analytics/BI systems and AI/LLM applications
- Python environment (3.11+)
- Anthropic API key (bring your own)

## Setup Instructions

### 1. Clone and install dependencies

```bash
# Clone the repository
git clone <repo-url>
cd ai-analytics-eval-workshop

# Install dependencies using UV
uv sync
```

### 2. Set up your API key

Copy the example environment file and add your key:
```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

### 3. Verify setup

```bash
uv run python demo/text2sql_simple.py --test
```

## Workshop Structure (3 hours)

| Part | Duration | Content |
|------|----------|---------|
| Part 1 | 25 min | The Evaluation Challenge - Demo + case study |
| Break | 10 min | |
| Part 2 | 45 min | 4-Layer Evaluation Framework |
| Break | 10 min | |
| Part 3 | 50 min | Group Breakout: Design evaluation strategy |
| Break | 10 min | |
| Part 4 | 30 min | Production challenges, Q&A, take-home |

## Repository Structure

```
├── demo/                         # Live demo materials
│   ├── text2sql_simple.py        # Minimal Text2SQL demo (supports multiple models)
│   ├── chinook.db                # SQLite database
│   ├── failure_examples.md       # Pre-generated failure examples
│   └── model_comparison_scenarios.md  # Model comparison with expert commentary
├── exercises/                    # Hands-on exercises
│   ├── 01_spot_the_failure.md    # Individual exercise
│   └── 02_group_breakout/        # Group exercise materials
├── presentation/                 # Slides
│   └── 01_title.md ... 09_resources.md
├── resources/                    # Take-home materials
│   ├── framework_template.md     # Fillable evaluation template
│   ├── evaluation_checklist.md   # Practical checklist
│   ├── layer_research_grounding.md  # Research backing for each layer
│   └── references.md             # Full reference list
└── supplementary/                # Optional deep-dive content
    ├── pinterest_case_study.md   # Industry case study
    ├── agentic_text2sql_future.md # Agentic approaches discussion
    └── metrics_reference_guide.md # Detailed metrics reference
```

## Key Takeaways

1. **Traditional ML metrics (accuracy, F1) are necessary but insufficient** — they miss semantic failures that impact business decisions.

2. **The 4-layer evaluation framework provides a systematic approach**: Syntactic → Semantic → Business Logic → Human Alignment.

3. **Evaluation must be designed before deployment, not after incidents**.

## License

MIT

