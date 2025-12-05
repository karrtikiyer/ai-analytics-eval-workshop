# Metrics Reference Guide for Text2SQL Evaluation

**Supplementary Material** - Use as reference during workshop or share with participants post-workshop

This guide provides precise metric definitions grounded in industry research and benchmarks. Each section clearly distinguishes between **research-backed facts** and **practical guidance**.

---

## How to Use This Guide

| Symbol | Meaning |
|--------|---------|
| 📊 | **Research-backed** - Defined in academic literature or industry reports |
| 🎯 | **Practical guidance** - Best practice recommendation, not universal standard |
| ⚠️ | **Honest gap** - No industry consensus; your mileage will vary |

---

## Part 1: Technical Metrics (Layers 1-2)

### Layer 1: Syntactic Metrics

#### 📊 Execution Success Rate

**Definition:** Percentage of generated SQL queries that execute without runtime errors.

**Formula:**
```
Execution Success Rate = (Queries that execute successfully / Total queries generated) × 100
```

**What it catches:**
- SQL syntax errors
- Invalid table/column references
- Type mismatches
- Missing joins

**Industry context:**
- This is table stakes - should be 95%+ in any production system
- Lower rates indicate fundamental prompt or schema issues

**Limitation:** A query can execute successfully and still return completely wrong results.

---

#### 📊 Schema Compliance Rate

**Definition:** Percentage of queries that only reference valid schema elements (tables, columns, functions).

**Formula:**
```
Schema Compliance Rate = (Queries with all valid references / Total queries) × 100
```

**How to measure:**
1. Parse generated SQL
2. Extract all table and column references
3. Validate against actual database schema
4. Flag any hallucinated elements

**Common hallucinations to detect:**
- Non-existent columns (e.g., `quarter` when only `InvoiceDate` exists)
- Non-existent tables
- Invalid function names for the SQL dialect

---

### Layer 2: Semantic Metrics

#### 📊 Exact Match (EM)

**Definition:** Percentage of generated SQL queries that exactly match a reference SQL query (after normalization).

**Source:** Spider benchmark (Yale, 2018)

**Formula:**
```
Exact Match = (Queries matching reference exactly / Total queries) × 100
```

**Normalization typically includes:**
- Lowercase conversion
- Whitespace normalization
- Alias standardization

**Limitation:** Two SQL queries can be semantically equivalent but syntactically different:
```sql
-- These are equivalent but won't exact-match:
SELECT * FROM users WHERE age > 21
SELECT * FROM users WHERE 21 < age
```

**When to use:** Academic benchmarking, comparing model versions

---

#### 📊 Execution Accuracy (EX)

**Definition:** Percentage of generated SQL queries that return the same result set as a reference query when executed.

**Source:** Spider benchmark, BIRD benchmark

**Formula:**
```
Execution Accuracy = (Queries returning correct results / Total queries) × 100
```

**Why it's better than Exact Match:**
- Handles syntactic variations
- Tests actual behavior, not string matching
- More representative of real-world success

**How to implement:**
1. Execute generated SQL against test database
2. Execute reference SQL against same database
3. Compare result sets (order-independent for unordered queries)
4. Mark as correct if results match

**Considerations:**
- Result set comparison can be tricky (floating point precision, NULL handling)
- Some queries are non-deterministic (need ORDER BY for consistent comparison)

---

#### 📊 Valid Efficiency Score (VES)

**Definition:** Execution accuracy weighted by query efficiency (runtime).

**Source:** BIRD benchmark (2023)

**Formula:**
```
VES = EX × sqrt(Reference_Time / Generated_Time)  [if Generated_Time ≤ Reference_Time]
VES = EX × (Reference_Time / Generated_Time)      [if Generated_Time > Reference_Time]
```

**When to use:** When query performance matters, not just correctness

**Practical note:** For most evaluation purposes, Execution Accuracy is sufficient. VES matters for production systems where slow queries impact user experience.

---

### Benchmark Ranges (Research-Backed)

#### 📊 Spider Benchmark (Academic, Cleaner Data)

| Model Type | Execution Accuracy |
|------------|-------------------|
| State-of-the-art (2024) | 85-91% |
| Good commercial LLM | 75-85% |
| Basic prompting | 60-75% |

**Context:** Spider uses well-normalized databases with clear schemas. Easier than production.

---

#### 📊 BIRD Benchmark (Harder, Realistic)

| Model Type | Execution Accuracy |
|------------|-------------------|
| State-of-the-art (2024) | 55-65% |
| Good commercial LLM | 45-55% |
| Basic prompting | 30-45% |

**Context:** BIRD uses "dirty" databases with ambiguous schemas, closer to real-world conditions.

---

#### 📊 Production Reality (Pinterest, 2024)

| Metric | Value | Context |
|--------|-------|---------|
| First-shot acceptance rate | **40%** | After optimization (was 20% initially) |
| Queries needing editing | **60%** | Users modify generated SQL |
| Metadata impact | 40% → 90% | Table documentation dramatically improves accuracy |

**Source:** Pinterest Engineering Blog, "How We Built Text-to-SQL at Pinterest"

**Key insight from Pinterest:**
> "The tasks in this benchmark were substantially easier than the problems our users face."

⚠️ **Warning:** Your production accuracy will likely be lower than benchmarks suggest.

---

## Part 2: Semantic & Business Metrics (Layers 2-3)

### 🎯 Golden Dataset Accuracy

**Definition:** Percentage of test queries where your system returns the expected answer.

**Formula:**
```
Golden Dataset Accuracy = (Correct answers / Total test queries) × 100
```

**How to build a golden dataset:**

1. **Start with real questions** - Collect actual user queries (anonymized)
2. **Define expected answers** - Have a domain expert write/validate the SQL
3. **Cover edge cases** - Include ambiguous questions, complex joins, date handling
4. **Minimum size:** 50-100 queries for initial evaluation
5. **Maintain over time** - Add failed production queries to the dataset

**What makes a good test case:**

| Component | Requirement |
|-----------|-------------|
| Question | Natural language, as user would ask |
| Expected SQL | Validated by domain expert |
| Expected Result | Actual data output (or result signature) |
| Difficulty Tag | Easy/Medium/Hard for analysis |
| Category | Type of query (aggregation, join, filter, etc.) |

---

### 🎯 Sampling-Based Expert Review

**Definition:** Accuracy based on domain expert validation of sampled outputs.

**Formula:**
```
Expert Approval Rate = (Expert-approved queries / Sampled queries) × 100
```

**Sampling strategy:**

| Risk Level | Sample Size | Frequency |
|------------|-------------|-----------|
| High-stakes (financial, executive) | 20-30% | Weekly |
| Medium-stakes (operational) | 5-10% | Weekly |
| Low-stakes (exploratory) | 1-5% | Monthly |

**Review process:**
1. Randomly sample N queries from production
2. Expert reviews: Question → Generated SQL → Result
3. Expert marks: Correct / Incorrect / Partially Correct
4. Track trends over time

⚠️ **Honest gap:** This is labor-intensive. There's no automated substitute for domain expertise at Layer 3.

---

### ⚠️ Business Rule Compliance

**Definition:** Percentage of queries that correctly apply documented business rules.

**Challenge:** This metric assumes:
1. Business rules are documented (often they're not)
2. You can automatically check compliance (usually you can't)

**Practical approach:**

Instead of trying to automate, track these **proxy metrics**:

| Proxy Metric | What It Indicates |
|--------------|-------------------|
| **Known-error rate** | Queries hitting documented failure patterns |
| **Rule-specific test cases** | Pass rate on tests designed per business rule |
| **Expert correction rate** | How often experts correct business logic specifically |

**Example business rule test cases:**

```markdown
## Rule: "Revenue" excludes cancelled orders

Test: "What was Q4 revenue?"
Expected SQL must include: WHERE status != 'cancelled'
Check: Does generated SQL include this filter?
```

⚠️ **Reality:** Most organizations discover business rules through failures, not documentation.

---

## Part 3: User-Centric Metrics (Layer 4)

### 🎯 Task Completion Rate

**Definition:** Percentage of user sessions where the user achieved their apparent goal.

**Formula:**
```
Task Completion Rate = (Successful sessions / Total sessions) × 100
```

**Signals of success:**
- User exported data
- User didn't rephrase the same question
- User gave positive feedback
- Session ended without abandonment

**Signals of failure:**
- Multiple rephrases of same question
- Session abandonment (left without result)
- Negative feedback
- Immediate follow-up "that's not what I meant"

---

### 🎯 User Satisfaction Score

**Options:**

| Method | Scale | When to Use |
|--------|-------|-------------|
| **Thumbs up/down** | Binary | Every response (low friction) |
| **Star rating** | 1-5 | Selected responses |
| **NPS** | 0-10 | Periodic survey |
| **CSAT** | 1-5 | Post-session |

**Implementation tip:** Start with thumbs up/down on every response. It's low friction and provides continuous signal.

---

### 🎯 Clarification Request Rate

**Definition:** How often the system asks for clarification vs. makes assumptions.

**Formula:**
```
Clarification Rate = (Queries where system asked for clarification / Ambiguous queries) × 100
```

**Why it matters:**
- Too low = System guesses, often wrong
- Too high = Annoying user experience
- Target: Clarify on genuinely ambiguous business terms

**Ambiguous triggers to detect:**
- "best" (best by what measure?)
- "active" (what defines active?)
- "recent" (how recent?)
- Time periods without year (fiscal vs. calendar?)

---

### 🎯 Session Abandonment Rate

**Definition:** Percentage of sessions where user left without completing apparent task.

**Formula:**
```
Abandonment Rate = (Abandoned sessions / Total sessions) × 100
```

**Abandonment signals:**
- No query executed after question asked
- Left within 30 seconds of seeing result
- Closed without export or follow-up

---

## Part 4: Benchmark Context

### Why Production ≠ Benchmarks

| Factor | Benchmark | Production |
|--------|-----------|------------|
| **Schema complexity** | 5-20 tables, well-normalized | Hundreds to thousands of tables |
| **Column naming** | Clear, descriptive | Legacy, abbreviated, inconsistent |
| **Documentation** | Schema provided | Often missing or outdated |
| **Question ambiguity** | Carefully crafted | Natural, messy, ambiguous |
| **Business context** | None required | Critical for correctness |

**Pinterest's observation:**
> "The performance of text-to-SQL in a real world setting is significantly different to that in existing benchmarks, which tend to use a small number of well-normalized tables."

---

### Setting Your Own Baseline

**Step 1: Measure current state**
```
Run 50-100 representative queries through your system
Have domain expert validate each result
Calculate: What % are fully correct?
```

**Step 2: Contextualize**
- Simple schema (< 20 tables, clear names): Expect 60-80%
- Medium schema (20-100 tables, some complexity): Expect 40-60%
- Complex schema (100+ tables, legacy naming): Expect 20-40%

**Step 3: Set improvement targets**
- 10% improvement per quarter is aggressive but achievable
- Focus on high-impact query types first

⚠️ **Don't compare to benchmarks directly.** Compare to your own baseline over time.

---

## Part 5: Implementation Checklist

### Building Your Golden Test Dataset

- [ ] **Collect 50+ real user questions** (anonymized if needed)
- [ ] **Have domain expert write reference SQL** for each
- [ ] **Execute and capture expected results**
- [ ] **Tag by difficulty and query type**
- [ ] **Include known failure cases** from production
- [ ] **Review and update quarterly**

### Structuring Expert Review

- [ ] **Define sampling rate** based on risk level
- [ ] **Create review template** (Question / SQL / Result / Verdict)
- [ ] **Schedule regular review sessions** (weekly for high-stakes)
- [ ] **Track approval rate trends** over time
- [ ] **Feed findings back** to golden dataset

### Metrics to Track Over Time

| Metric | Layer | Frequency | Owner |
|--------|-------|-----------|-------|
| Execution Success Rate | 1 | Real-time | DevOps |
| Golden Dataset Accuracy | 2 | Weekly | Data Science |
| Expert Approval Rate | 3 | Weekly | Domain Experts |
| User Satisfaction | 4 | Continuous | Product |
| Task Completion | 4 | Weekly | Product |

---

## Quick Reference Card

### Layer 1 (Syntactic)
| Metric | Target | Measurement |
|--------|--------|-------------|
| Execution Success | 95%+ | Automated |
| Schema Compliance | 99%+ | Automated |

### Layer 2 (Semantic)
| Metric | Target | Measurement |
|--------|--------|-------------|
| Execution Accuracy | Baseline + 10%/quarter | Golden dataset |
| First-shot Acceptance | Track trend | Production logs |

### Layer 3 (Business Logic)
| Metric | Target | Measurement |
|--------|--------|-------------|
| Expert Approval | Track trend | Sampling |
| Known-rule Compliance | 100% | Rule-specific tests |

### Layer 4 (Human Alignment)
| Metric | Target | Measurement |
|--------|--------|-------------|
| User Satisfaction | >4.0/5 or >70% positive | Feedback |
| Task Completion | Track trend | Session analysis |

---

## References

1. **Spider Benchmark** - https://yale-lily.github.io/spider
   - Defines Exact Match (EM) and Execution Accuracy (EX)
   
2. **BIRD Benchmark** - https://bird-bench.github.io/
   - Realistic benchmark with Valid Efficiency Score (VES)
   
3. **Pinterest Engineering** - "How We Built Text-to-SQL at Pinterest"
   - Production metrics: 40% first-shot, metadata impact
   
4. **arxiv 2501.09310** - "A Study of ICL-Based Text-to-SQL Errors"
   - 37.3% error rate, 30.9% semantic errors
   
5. **Apple ML Research** - "Fundamental Challenges in Evaluating Text2SQL"
   - Benchmark quality issues and evaluation biases

---

*This guide is designed to be practical, not comprehensive. Focus on metrics you can actually measure and act on.*

