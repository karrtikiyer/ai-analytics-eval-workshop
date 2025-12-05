# Text2SQL Model Comparison: Failure Scenarios

A curated set of queries demonstrating how different Claude models fail at different evaluation layers.

**Purpose:** Use these scenarios during the workshop to show that:
1. Weaker models fail obviously (Layer 1)
2. Stronger models fail subtly (Layers 2-4)
3. Evaluation is needed regardless of model capability

---

## Quick Reference: Models

| Model Key | Full Model ID | Capability | Best For Demonstrating |
|-----------|---------------|------------|------------------------|
| `haiku3` | claude-3-haiku-20240307 | Lower | Layer 1 failures (syntax, instruction following) |
| `haiku35` | claude-3-5-haiku-20241022 | Medium | Mix of Layer 1-2 failures |
| `sonnet35` | claude-3-5-sonnet-20241022 | High | Layer 2-3 subtle failures |
| `sonnet4` | claude-sonnet-4-20250514 | Very High | Layer 3-4 subtle failures |

---

## Scenario 1: Q4 Sales Query

**Question:** "Show me Q4 sales"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me Q4 sales"` | ❌ Syntax Error | Included explanatory text before SQL | **Layer 1 failure.** Model didn't follow "return ONLY SQL" instruction. This would be caught by basic execution testing. |
| haiku35 | `uv run python demo/text2sql_simple.py -m haiku35 -q "Show me Q4 sales"` | ✅ Returns $568.44 | Assumed calendar Q4 (Oct-Dec) | **Layer 3 potential failure.** What if company uses fiscal Q4? No clarification asked. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me Q4 sales"` | ✅ Returns $568.44 | Assumed calendar Q4 (Oct-Dec) | **Layer 3 potential failure.** Same assumption, just better SQL syntax. Strong models make the same business logic errors. |

**Workshop Point:** Even the best model assumes "Q4" means calendar quarter. Neither asked: "Do you use fiscal or calendar year?"

---

## Scenario 2: Revenue by Quarter

**Question:** "Show me total revenue by quarter"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me total revenue by quarter"` | ⚠️ Returns NULL for quarter | Used `%Q` format specifier that doesn't exist in SQLite | **Layer 2 failure.** SQL executed but returned meaningless data. Traditional metrics would show "success" but answer is wrong. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me sales by quarter for 2021"` | ✅ Returns Q1-Q4 breakdown | Correctly derived quarter using CASE statement | **Success** at Layers 1-2. But still assumes calendar quarters (Layer 3 question). |

**Workshop Point:** Haiku's query EXECUTED successfully (Layer 1 pass) but returned NULL (Layer 2 fail). This is the "confidently wrong" problem.

---

## Scenario 3: Active Customers

**Question:** "How many active customers do we have?"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "How many active customers do we have?"` | Returns 59 | Interpreted "active" as `SupportRepId IS NOT NULL` | **Layer 3 failure.** Business definition of "active" is usually "made recent purchase," not "has support rep assigned." |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "How many active customers do we have?"` | Returns 59 | Ignored "active" entirely, counted ALL customers | **Layer 3 failure.** Different wrong interpretation. Pretended "active" wasn't there. |

**Workshop Point:** Both models returned 59, but for DIFFERENT wrong reasons. Neither asked: "What does 'active' mean in your business?"

---

## Scenario 4: Best Customers

**Question:** "Show me our best customers"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me our best customers"` | Returns top customers | Assumed "best" = highest total spend | **Layer 3-4 failure.** "Best" could mean: highest LTV, most frequent, longest tenure, highest margin, best NPS score. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me our best customers"` | Returns top 10 by spend | Same assumption, picked top 10 | **Layer 3-4 failure.** Why 10? Why not 5 or 20? Why total spend vs. frequency? No clarification. |

**Workshop Point:** "Best" is a loaded business term. Any interpretation without clarification is a guess.

---

## Scenario 5: Last Month's Revenue

**Question:** "Show me last month's revenue"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me last month's revenue"` | Returns $45.66 | Wrong date range logic in SQL | **Layer 2 failure.** The WHERE clause logic was subtly incorrect. Result looks plausible but is wrong. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me last month's revenue"` | Returns $49.62 | Correct date logic | **Potential Layer 3 issue.** Uses current date - what if user meant "last month" relative to some report date? |

**Workshop Point:** Different models, different numbers. Without a golden dataset, which is right?

---

## Scenario 6: Cancelled Orders (Schema Limitation)

**Question:** "Show me cancelled orders"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me cancelled orders"` | Returns empty | Interpreted as "invoices without line items" | **Layer 2-3 failure.** Creative but wrong. Schema has no "cancelled" concept - model should say so. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me cancelled orders"` | ❌ Syntax Error | Too verbose - explained schema limitation | **Layer 1 failure.** Ironically, the smart model failed because it tried to be helpful by explaining. |

**Workshop Point:** When the schema can't answer a question, models either guess wrong or break. Neither is good.

---

## Scenario 7: Sales by Category

**Question:** "Show me sales by category"

| Model | Command | Result | Issue | Expert Commentary |
|-------|---------|--------|-------|-------------------|
| haiku3 | `uv run python demo/text2sql_simple.py -m haiku3 -q "Show me sales by category"` | Returns by Genre | Interpreted "category" as Genre (reasonable for music store) | **Layer 4 consideration.** Is Genre what the user meant? MediaType? Album? Artist? Should have clarified. |
| sonnet4 | `uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me sales by category"` | Returns by Genre | Same interpretation | Both made same assumption. Without clarification, we don't know if it's right. |

**Workshop Point:** Even when both models agree, that doesn't mean it's correct. They could both be wrong in the same way.

---

## Summary: Failure Mode Distribution

| Failure Type | Haiku 3 | Haiku 3.5 | Sonnet 4 |
|--------------|---------|-----------|----------|
| **Layer 1** (Syntax/Schema) | Common | Rare | Very Rare |
| **Layer 2** (Wrong Logic) | Common | Sometimes | Rare |
| **Layer 3** (Business Rules) | Always | Always | Always |
| **Layer 4** (User Intent) | Always | Always | Always |

**Key Insight:** As models get better, failures shift from obvious (Layer 1) to subtle (Layer 3-4). This makes evaluation MORE important, not less.

---
## Running All Scenarios

```bash
# Quick test of all scenarios
cd ai-analytics-eval-workshop

# Layer 1 failures (Haiku 3)
uv run python demo/text2sql_simple.py -m haiku3 -q "Show me Q4 sales"
uv run python demo/text2sql_simple.py -m haiku3 -q "Show me total revenue by quarter"

# Layer 2-3 failures (Sonnet 4)
uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me Q4 sales"
uv run python demo/text2sql_simple.py -m sonnet4 -q "How many active customers do we have?"
uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me our best customers"
uv run python demo/text2sql_simple.py -m sonnet4 -q "Show me last month's revenue"

# Comparison
uv run python demo/text2sql_simple.py -m haiku3 -q "How many active customers do we have?"
uv run python demo/text2sql_simple.py -m sonnet4 -q "How many active customers do we have?"
# Same answer (59), different wrong reasons!
```


