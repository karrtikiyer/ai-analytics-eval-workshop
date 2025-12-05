# 4-Layer Evaluation Framework Cheatsheet

Quick reference for designing evaluation at each layer.

---

## Layer 1: Syntactic Evaluation

### What It Checks
- Is the output well-formed?
- Does it follow the expected format/schema?
- Can it be executed/parsed?

### For Text2SQL
- SQL syntax validity
- Schema compliance (tables/columns exist)
- Query executes without error



### Common Metrics
| Metric | Description |
|--------|-------------|
| Parse success rate | % of outputs that parse correctly |
| Execution success rate | % of queries that execute |
| Schema compliance rate | % with valid table/column refs |

### Detection Methods
- Automated syntax checkers
- Schema validation against data dictionary
- Execution testing in sandbox environment

### Typical Ownership
DevOps / Infrastructure (automated)

---

## Layer 2: Semantic Evaluation

### What It Checks
- Does the output answer the question asked?
- Is the logic correct?
- Are the right data sources/filters used?

### For Text2SQL
- Query retrieves the right data
- Aggregations are correct
- Filters match the question


### Common Metrics
| Metric | Description |
|--------|-------------|
| Execution accuracy | % matching expected results |
| Faithfulness score | Response grounded in sources |
| Retrieval precision | Relevant docs in top-k |

### Detection Methods
- Golden test datasets with known answers
- LLM-as-judge for semantic comparison
- Human evaluation sampling

### Typical Ownership
Data Science / ML Engineers

---

## Layer 3: Business Logic Evaluation

### What It Checks
- Does it apply correct business definitions?
- Does it follow domain rules?
- Would a domain expert accept this answer?

### For Text2SQL
- Correct metric definitions (e.g., "revenue")
- Correct time period handling (fiscal vs. calendar)
- Proper exclusions (test data, cancelled orders)



### Common Metrics
| Metric | Description |
|--------|-------------|
| Business rule compliance | % following documented rules |
| Definition accuracy | Metric definitions match specs |
| Domain expert approval | Expert validation rate |

### Detection Methods
- Business rule engine validation
- Golden datasets with domain-verified answers
- Domain expert review (sampling)

### Typical Ownership
Domain Experts / Business Analysts

---

## Layer 4: Human Alignment Evaluation

### What It Checks
- Does it address the user's real intent?
- Does it express appropriate uncertainty?
- Does it provide actionable information?

### For Text2SQL
- Ambiguous questions handled properly
- Assumptions are stated
- Results include useful context



### Common Metrics
| Metric | Description |
|--------|-------------|
| User satisfaction | Survey/rating scores |
| Task completion | User achieved their goal |
| Clarification rate | Appropriate clarifying questions |

### Detection Methods
- User feedback loops
- A/B testing different response styles
- Follow-up question analysis
- Session success tracking

### Typical Ownership
Product / UX Teams

---

## Layer Dependencies

```
Layer 4: Human Alignment
    ↑ (requires)
Layer 3: Business Logic
    ↑ (requires)
Layer 2: Semantic
    ↑ (requires)
Layer 1: Syntactic
```

**Key insight:** A failure at a lower layer propagates up. You can't evaluate business logic if the query doesn't execute.

---

## Evaluation Effort vs. Coverage

| Layer | Automation | Human Input | Coverage |
|-------|------------|-------------|----------|
| 1 | High | None | 100% |
| 2 | Medium | Low | 80-100% |
| 3 | Low | High | Sample |
| 4 | Low | High | Sample |

---

## Common Pitfalls

### Layer 1
- ❌ Only checking syntax, not schema compliance
- ❌ Not testing against real database
- ✅ Automated, run on 100% of queries

### Layer 2
- ❌ No golden test datasets
- ❌ Only checking if query runs, not if it's right
- ✅ Diverse test cases covering edge cases

### Layer 3
- ❌ Business rules not documented
- ❌ Assuming LLM knows business context
- ✅ Explicit business rule definitions

### Layer 4
- ❌ Only relying on user complaints
- ❌ Not tracking clarification opportunities
- ✅ Proactive feedback collection

---

## Quick Decision Guide

**"Which layer should we focus on?"**

| If your main risk is... | Focus on... |
|------------------------|-------------|
| System crashes, errors | Layer 1 |
| Wrong data, bad logic | Layer 2 |
| Domain misinterpretation | Layer 3 |
| User confusion/mistrust | Layer 4 |

**Start with Layers 1-2 (technical), iterate toward 3-4 (business/human).**

