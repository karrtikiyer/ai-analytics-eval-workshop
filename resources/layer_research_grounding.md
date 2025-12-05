# Layer-to-Research Grounding

This document maps each evaluation layer to supporting AI research, providing credibility and depth for the 4-Layer Evaluation Framework.

---

## Layer 1: Syntactic Evaluation

**What it covers:** SQL validity, schema compliance, execution success

### Supporting Research

| Research | Key Finding | How It Supports Layer 1 |
|----------|-------------|-------------------------|
| **Spider Benchmark** | Standard cross-domain Text2SQL benchmark | Provides execution accuracy as baseline metric |
| **BIRD Benchmark** | Tests against "dirty" databases with realistic complexity | Shows that schema compliance is harder with real-world data |
| **Apple Text2SQL Research** | Identifies "prediction errors" from schema mismatches | Documents hallucinated columns as a major error category |

### Key Statistics
- Schema hallucination is documented as a primary failure mode in ICL-based Text2SQL systems
- Basic syntax errors are actually a minority of failures (~7% per arxiv study)

### Implication
> Layer 1 is necessary but catches only the obvious failures. Most teams over-invest here.

---

## Layer 2: Semantic Evaluation

**What it covers:** Query logic correctness, right data retrieved, answers the literal question

### Supporting Research

| Research | Key Finding | How It Supports Layer 2 |
|----------|-------------|-------------------------|
| **"A Study of In-Context-Learning-Based Text-to-SQL Errors"** (Jan 2025) | 37.3% of queries contain errors; **30.9% are semantic** (not syntax) | Proves semantic errors are the dominant failure mode |
| **Apple "Fundamental Challenges in Evaluating Text2SQL"** | Benchmark datasets have quality issues; match functions introduce bias | Shows that even "gold standard" semantic evaluation is flawed |
| **FLEX Metric** (Sept 2024) | Uses LLM to emulate human expert evaluation | Proposes solution for semantic evaluation at scale |

### Key Statistics
- **30.9%** of Text2SQL errors are semantic - query executes but returns wrong data
- **37.3%** overall error rate even with modern LLMs
- False positive rate in benchmarks masks true semantic failures

### Research Link
> arxiv.org/html/2501.09310v1 - "A Study of In-Context-Learning-Based Text-to-SQL Errors"

### Implication
> Layer 2 failures are invisible to traditional metrics. You need golden test datasets with verified answers.

---

## Layer 3: Business Logic Evaluation

**What it covers:** Correct business definitions, domain rules, expert validation

### Supporting Research

| Research | Key Finding | How It Supports Layer 3 |
|----------|-------------|-------------------------|
| **Numbers Station Case Study** | Documents real enterprise failures from wrong business definitions | Shows fiscal calendar, metric definition errors in production |
| **Pinterest Text2SQL Blog** | Production system required extensive business context encoding | Demonstrates scale of business rule complexity |
| **Wren AI "Reducing Hallucinations"** | Business terms like "revenue" have multiple valid interpretations | Highlights need for explicit business rule documentation |

### Key Failure Modes Documented
1. **Fiscal vs. Calendar periods** - Common in financial contexts
2. **Metric definitions** - "Revenue" can mean gross, net, recognized, booked
3. **Exclusion rules** - Test accounts, cancelled orders, internal transactions
4. **Aggregation logic** - Weighted vs. simple averages

### Industry Evidence
> Numbers Station: "The model generated syntactically correct SQL that would execute, but the business logic was wrong in ways that weren't obvious without domain expertise."

### Implication
> Layer 3 requires human domain experts. No amount of prompt engineering solves undocumented business rules.

---

## Layer 4: Human Alignment Evaluation

**What it covers:** User intent understanding, appropriate uncertainty, actionable responses

### Supporting Research

| Research | Key Finding | How It Supports Layer 4 |
|----------|-------------|-------------------------|
| **LangSmith Monitoring Patterns** | User feedback loops essential for production LLM apps | Provides framework for collecting Layer 4 signals |
| **"Rethinking Agentic Workflows"** (Bosch Research) | Extra workflow steps yield mixed results | Shows that more sophisticated systems don't guarantee user alignment |
| **Thomson Reuters: Humans in the Loop** | Automatic evaluation misses nuances humans catch | Argues for human involvement in evaluation |

### Key Signals for Layer 4
1. **Follow-up questions** - User had to clarify or rephrase
2. **Session abandonment** - User gave up on the system
3. **Rephrasing patterns** - Same question asked multiple ways
4. **Task completion** - Did user achieve their goal?

### Industry Practice
> Production systems track "clarification rate" - how often the system asks for clarification vs. guesses

### Implication
> Layer 4 is hardest to automate. Requires user feedback mechanisms and session analysis.

---

## Cross-Layer Research

### Comprehensive Studies

| Research | Layers Covered | Key Contribution |
|----------|---------------|------------------|
| **Apple "Fundamental Challenges"** | 1, 2, 3 | Unified taxonomy of ALL Text2SQL limitations |
| **Think2SQL** | 1, 2 | Shows reasoning traces improve complex queries |
| **HEXGEN-TEXT2SQL** | 1, 2 | Production deployment and scaling patterns |

### Key Insight from Research
> "The more capable the model, the more subtle the failures become. Advanced models rarely fail at Layer 1, but consistently fail at Layers 3-4."

---

## How to Use This Document

### During Workshop
- Reference specific statistics when challenged ("Research shows 30.9% are semantic errors...")
- Point to case studies for credibility ("Pinterest documented this same pattern...")

### Post-Workshop
- Share with attendees as "further reading" organized by layer
- Each layer has concrete research backing

### For Your Own Systems
- Use the research to justify investment in specific evaluation layers
- "Apple's research shows benchmark quality issues" → Justifies custom golden datasets

---

## Quick Reference: Research by Claim

| Claim You Make | Supporting Source |
|----------------|-------------------|
| "37.3% of queries have errors" | arxiv.org/html/2501.09310v1 |
| "30.9% are semantic, not syntax" | arxiv.org/html/2501.09310v1 |
| "Benchmarks have quality issues" | machinelearning.apple.com/research/evaluating-text2sql-solutions |
| "Production systems have fiscal calendar errors" | numbersstation.ai case study |
| "Pinterest needed extensive business context" | medium.com/pinterest-engineering |
| "LLM-as-judge can scale evaluation" | FLEX metric (arxiv.org/abs/2409.19014) |

---



