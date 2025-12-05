# References & Further Reading

Curated resources for AI analytics evaluation, organized by topic.

---

## Research Papers

### Text2SQL Evaluation

**Fundamental Challenges in Evaluating Text2SQL Solutions**
- Authors: Apple Machine Learning Research
- Link: https://machinelearning.apple.com/research/evaluating-text2sql-solutions
- Key insight: Unified taxonomy of Text2SQL limitations; identifies benchmark data quality issues and evaluation biases

**A Study of In-Context-Learning-Based Text-to-SQL Errors** (January 2025)
- Link: https://arxiv.org/html/2501.09310v1
- Key insight: 37.3% of generated SQL queries contain errors; 30.9% are semantic problems (not syntax)
- Useful for: Understanding failure mode distribution

**FLEX: A Reliable Text-to-SQL Benchmark Metric** (September 2024)
- Link: https://arxiv.org/abs/2409.19014
- Key insight: Uses LLM to emulate human expert evaluation; reduces false positives/negatives
- Useful for: Layer 2 evaluation approaches

### Text2SQL Methods & Improvements

**Think2SQL: Reinforcing LLM Reasoning for Text-to-SQL**
- Link: https://arxiv.org/abs/2504.15077
- Key insight: SFT with reasoning traces + RL improves complex queries; smaller models can match larger ones
- Useful for: Understanding what improves Text2SQL quality

**Rethinking Agentic Workflows: Test-Time Scaling Strategies** 
- Link: https://arxiv.org/abs/2510.10885
- Key insight: Divide-and-conquer prompting and few-shot demos help; extra workflow steps yield mixed results
- Useful for: Production deployment strategies

---

## Industry Case Studies

**How We Built Text-to-SQL at Pinterest**
- Link: https://medium.com/pinterest-engineering/how-we-built-text-to-sql-at-pinterest-30bad30dabff
- Key insight: Production architecture patterns; challenges at scale
- Useful for: Real-world implementation reference

**A Case Study: Text-to-SQL Failures on Enterprise Data** (Numbers Station)
- Link: https://www.numbersstation.ai/a-case-study-text-to-sql-failures-on-enterprise-data/
- Key insight: Documents real enterprise failures; shows where production systems break
- Useful for: Understanding business impact of failures

**Reducing Hallucinations in Text-to-SQL** (Wren AI, January 2025)
- Link: https://medium.com/wrenai/reducing-hallucinations-in-text-to-sql-building-trust-and-accuracy-in-data-access-176ac636e208
- Key insight: Practical techniques for reducing hallucinations
- Useful for: Implementation guidance

---

## Evaluation Frameworks & Tools

### For Text2SQL

**Spider Benchmark**
- Link: https://yale-lily.github.io/spider
- Description: Large-scale cross-domain Text2SQL benchmark
- Limitation: May not represent your specific domain

**BIRD Benchmark**
- Link: https://bird-bench.github.io/
- Description: More challenging benchmark with "dirty" and complex databases
- Useful for: Testing against realistic conditions


---

## Vendor Solutions



### Text2SQL Platforms

- **Vanna.ai**: https://vanna.ai/ - Open source Text2SQL with RAG
- **Dataherald**: https://www.dataherald.com/ - Enterprise Text2SQL
- **AI2SQL**: https://www.ai2sql.io/ - SQL generation from natural language

---



