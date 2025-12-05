# Pre-Generated Failure Examples

These examples demonstrate how Text2SQL systems can fail at different evaluation layers while passing traditional metrics.

Use these during the workshop as reliable demo content - they show exact failure modes without depending on live LLM behavior.

---

## The Setup: A "Successful" Text2SQL System

**Context:** A digital media company deployed a Text2SQL system for their sales analytics dashboard.

**Traditional Metrics (All Passing):**
- ✅ 95% query execution success rate
- ✅ Sub-1 second response time
- ✅ High user satisfaction in pilot testing

**Reality:** The system was confidently wrong in ways that impacted business decisions.

---

## Example 1: Schema Hallucination (Layer 1 Failure)

### User Question
> "Show me sales by quarter for 2021"

### Generated SQL
```sql
SELECT quarter, SUM(Total) as total_sales
FROM Invoice
WHERE year = 2021
GROUP BY quarter
ORDER BY quarter
```

### What Happened
- ❌ **SQL Error:** `no such column: quarter`
- ❌ **SQL Error:** `no such column: year`

### Why It Failed
The LLM hallucinated columns that don't exist in the schema. The actual `Invoice` table has `InvoiceDate` (datetime), not separate `quarter` or `year` columns.

### Correct SQL Should Be
```sql
SELECT 
    CASE 
        WHEN CAST(strftime('%m', InvoiceDate) AS INTEGER) BETWEEN 1 AND 3 THEN 'Q1'
        WHEN CAST(strftime('%m', InvoiceDate) AS INTEGER) BETWEEN 4 AND 6 THEN 'Q2'
        WHEN CAST(strftime('%m', InvoiceDate) AS INTEGER) BETWEEN 7 AND 9 THEN 'Q3'
        ELSE 'Q4'
    END as quarter,
    SUM(Total) as total_sales
FROM Invoice
WHERE strftime('%Y', InvoiceDate) = '2021'
GROUP BY quarter
ORDER BY quarter
```

### Evaluation Layer
**Layer 1: Syntactic** - This would be caught by basic execution testing.

### Detection Method
- Run generated SQL against actual database schema
- Automated syntax and schema validation

---

## Example 2: Semantic Failure - Wrong Aggregation (Layer 2 Failure)

### User Question
> "What is our total revenue?"

### Generated SQL
```sql
SELECT SUM(Total) as total_revenue
FROM Invoice
```

### Execution Result
```
total_revenue
-------------
2328.60
```

### Why This "Passes" Traditional Metrics
- ✅ SQL is syntactically valid
- ✅ Query executes successfully
- ✅ Returns a number
- ✅ Fast response time

### Why This Is Actually Wrong

**The invoice table only has invoice totals. But:**

1. **What about line items?** Maybe the question meant track-level revenue:
```sql
SELECT SUM(UnitPrice * Quantity) as total_revenue
FROM InvoiceLine
```
Result: `2328.60` (same in this case, but conceptually different)

2. **By customer segment?** The user might have meant "by country" or "by customer type"

3. **What time period?** "Total" could mean:
   - All time (what the query returned)
   - Current year
   - Last 12 months
   - Since some business event

### The Semantic Problem
The query is **technically correct but semantically ambiguous**. Without understanding:
- Business context (what does "revenue" mean to this company?)
- Time scope (what period?)
- Granularity (summary vs. detailed?)

The system guessed, and there's no way to verify if it guessed correctly.

### Evaluation Layer
**Layer 2: Semantic** - Requires understanding if the query answers the actual question.

### Detection Method
- Compare results against known "golden" answers for test questions
- Semantic similarity between question intent and query structure
- Human review of query logic

---

## Example 3: Missing Business Logic (Layer 3 Failure)

### User Question
> "Show me our top 5 customers by revenue"

### Generated SQL
```sql
SELECT 
    c.FirstName || ' ' || c.LastName as customer_name,
    SUM(i.Total) as total_revenue
FROM Customer c
JOIN Invoice i ON c.CustomerId = i.CustomerId
GROUP BY c.CustomerId
ORDER BY total_revenue DESC
LIMIT 5
```

### Execution Result
```
customer_name    | total_revenue
-----------------|---------------
Helena Holý      | 49.62
Richard Cunningham| 47.62
Luis Rojas       | 46.62
Ladislav Kovács  | 45.62
Hugh O'Reilly    | 45.62
```

### Why This "Passes" Traditional Metrics
- ✅ SQL is syntactically valid
- ✅ Query executes successfully
- ✅ Returns reasonable-looking results
- ✅ Correctly joins tables

### Why This Might Be Business-Invalid

**Potential business rule violations:**

1. **Customer definition:** Does "customer" include:
   - Only active customers?
   - Only customers with verified payment?
   - Corporate vs. individual accounts?

2. **Revenue definition:** The company might define revenue as:
   - Gross sales (what this returns)
   - Net sales (after refunds)
   - Recognized revenue (after delivery)

3. **Time period:** Business reports typically need:
   - Specific fiscal periods
   - Comparable periods (YoY, QoQ)

4. **Currency handling:** If multi-currency:
   - Local currency vs. reporting currency?
   - Exchange rate at time of sale or report date?

### The Business Logic Problem
The SQL is semantically correct for a literal interpretation of the question, but **ignores business rules** that define how "customers" and "revenue" are officially counted.

### Evaluation Layer
**Layer 3: Business Logic** - Requires domain knowledge to validate.

### Detection Method
- Business rule engines that validate query logic
- Golden datasets with known correct answers
- Domain expert review

---

## Example 4: Ambiguous Intent (Layer 4 Failure)

### User Question
> "How are we doing in Europe?"

### Generated SQL
```sql
SELECT 
    BillingCountry as country,
    COUNT(*) as order_count,
    SUM(Total) as total_sales
FROM Invoice
WHERE BillingCountry IN ('Germany', 'France', 'United Kingdom', 'Portugal', 
                          'Czech Republic', 'Austria', 'Belgium', 'Denmark',
                          'Finland', 'Hungary', 'Ireland', 'Italy', 'Netherlands',
                          'Norway', 'Poland', 'Spain', 'Sweden')
GROUP BY BillingCountry
ORDER BY total_sales DESC
```

### Execution Result
```
country         | order_count | total_sales
----------------|-------------|------------
Germany         | 28          | 156.48
France          | 35          | 195.10
United Kingdom  | 21          | 112.86
...
```

### Why This "Passes" All Technical Metrics
- ✅ Syntactically valid
- ✅ Semantically reasonable interpretation
- ✅ Even applies some business logic (Europe country list)

### Why This Fails Human Alignment

**What did the user actually want to know?**

1. **"How are we doing"** could mean:
   - Sales performance (what the query returned)
   - Growth rate vs. last period
   - Comparison to targets/forecasts
   - Market share changes
   - Customer acquisition/retention
   - Profit margins

2. **"Europe"** interpretation:
   - Is the country list complete? (Missing Switzerland, etc.)
   - EU vs. geographic Europe?
   - Does the user's mental model of "Europe" match?

3. **Implicit expectations:**
   - The user probably wanted context (is this good or bad?)
   - Trend information (up or down?)
   - Comparison baseline

### The Human Alignment Problem
The system answered **a question** but not necessarily **the user's question**. It made assumptions about intent without clarifying or expressing uncertainty.

### What A Better Response Would Include
- Clarifying question: "Do you want to see sales, growth, or comparison to targets?"
- Uncertainty expression: "I interpreted 'Europe' as these 17 countries. Is that correct?"
- Context: "Europe represents X% of total revenue, up Y% from last period"

### Evaluation Layer
**Layer 4: Human Alignment** - Requires understanding user intent and expectations.

### Detection Method
- User feedback and satisfaction surveys
- A/B testing different response styles
- Intent classification and ambiguity detection
- Follow-up question analysis

---

## Summary: The 4-Layer Evaluation Framework

| Layer | What It Evaluates | Example Failure | Detection |
|-------|-------------------|-----------------|-----------|
| **1. Syntactic** | SQL validity, schema compliance | Hallucinated columns | Automated execution |
| **2. Semantic** | Query answers the literal question | Wrong aggregation logic | Golden datasets |
| **3. Business Logic** | Applies correct business rules | Wrong revenue definition | Domain expert review |
| **4. Human Alignment** | Addresses user's real intent | Ambiguous interpretation | User feedback |

---

## Key Insight

> **A query can pass all lower layers and still fail at a higher layer.**

Traditional metrics (execution success, latency) only cover Layer 1. Most production issues occur at Layers 2-4, where the query executes successfully but returns wrong or misleading information.

---

## Workshop Discussion Questions

1. Which failure mode would be most damaging in your organization?
2. What percentage of your evaluation coverage is at Layer 1 vs. Layers 2-4?
3. Who owns each evaluation layer in your organization?
4. What's the cost of a Layer 3 failure reaching production?

