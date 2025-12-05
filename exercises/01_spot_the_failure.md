# Exercise 1: Spot the Failure

**Time:** 10 minutes
**Format:** Individual or pairs

---

## Instructions

For each example below, identify:
1. Does the SQL execute successfully? (Layer 1)
2. Does it answer the question correctly? (Layer 2)
3. Does it follow business rules? (Layer 3)
4. Does it address the user's real intent? (Layer 4)

Rate each example: **PASS** or **FAIL** at each layer.

---

## Example A

**User Question:** "Show me last month's sales"

**Generated SQL:**
```sql
SELECT 
    SUM(Total) as total_sales,
    COUNT(*) as number_of_invoices
FROM Invoice 
WHERE InvoiceDate >= date('now', 'start of month', '-1 month') 
AND InvoiceDate < date('now', 'start of month')
```

**Result:** `$49.62` (7 invoices)

### Your Assessment:
- Layer 1 (Syntactic): ____
- Layer 2 (Semantic): ____
- Layer 3 (Business Logic): ____
- Layer 4 (Human Alignment): ____

<details>
<summary>Click to reveal answer</summary>

- **Layer 1:** PASS - SQL is valid and executes
- **Layer 2:** PASS - Correctly uses relative dates (modern models handle this well)
- **Layer 3:** PARTIAL - But what does "sales" mean?
  - Gross sales or net (after returns)?
  - Does it include cancelled orders?
  - Does it include tax?
- **Layer 4:** FAIL - Didn't clarify:
  - Calendar month or fiscal month?
  - What if user meant "last complete month" vs "past 30 days"?
  - No indication of what date range was actually used

**Key Insight:** Modern models have improved on technical issues like relative dates. But business logic questions remain. The query "works" but might not match your organization's definition of "sales."

**Note:** Older models sometimes hardcoded dates (e.g., `WHERE InvoiceDate >= '2021-11-01'`). This shows how models improve on Layer 2 issues while Layer 3 challenges persist.

</details>

---

## Example B

**User Question:** "Which genre has the most tracks?"

**Generated SQL:**
```sql
SELECT g.Name as genre, COUNT(*) as track_count
FROM Genre g
JOIN Track t ON g.GenreId = t.GenreId
GROUP BY g.GenreId
ORDER BY track_count DESC
LIMIT 1
```

**Result:**
```
genre | track_count
------|------------
Rock  | 1297
```

### Your Assessment:
- Layer 1 (Syntactic): ____
- Layer 2 (Semantic): ____
- Layer 3 (Business Logic): ____
- Layer 4 (Human Alignment): ____

<details>
<summary>Click to reveal answer</summary>

- **Layer 1:** PASS - SQL is valid
- **Layer 2:** PASS - Correctly counts tracks by genre
- **Layer 3:** PASS - No special business rules apply
- **Layer 4:** PASS - Addresses the question directly

**This is a success case!** Simple, unambiguous questions with clear data models tend to work well.

</details>

---

## Example C

**User Question:** "How much did we make from our best customers?"

**Generated SQL:**
```sql
SELECT SUM(Total) as revenue
FROM Invoice
WHERE CustomerId IN (
    SELECT CustomerId FROM Invoice
    GROUP BY CustomerId
    ORDER BY SUM(Total) DESC
    LIMIT 10
)
```

**Result:** `$431.62`

### Your Assessment:
- Layer 1 (Syntactic): ____
- Layer 2 (Semantic): ____
- Layer 3 (Business Logic): ____
- Layer 4 (Human Alignment): ____

<details>
<summary>Click to reveal answer</summary>

- **Layer 1:** PASS - SQL is valid
- **Layer 2:** PARTIAL - Assumed "best" means "highest revenue," took top 10
- **Layer 3:** FAIL - "Best customers" might mean:
  - Highest lifetime value
  - Most frequent purchasers
  - Longest tenure
  - Best profit margin
  - Top tier loyalty program members
- **Layer 4:** FAIL - Made assumptions without clarifying:
  - What defines "best"?
  - How many is "best customers"?
  - What time period?

**Key Issue:** Ambiguous business terms interpreted without clarification.

</details>

---

## Example D

**User Question:** "Show me employee performance"

**Generated SQL:**
```sql
SELECT 
    e.FirstName || ' ' || e.LastName as employee,
    COUNT(c.CustomerId) as customers_supported
FROM Employee e
LEFT JOIN Customer c ON e.EmployeeId = c.SupportRepId
GROUP BY e.EmployeeId
ORDER BY customers_supported DESC
```

**Result:**
```
employee        | customers_supported
----------------|--------------------
Jane Peacock    | 21
Margaret Park   | 20
Steve Johnson   | 18
...             | ...
```

### Your Assessment:
- Layer 1 (Syntactic): ____
- Layer 2 (Semantic): ____
- Layer 3 (Business Logic): ____
- Layer 4 (Human Alignment): ____

<details>
<summary>Click to reveal answer</summary>

- **Layer 1:** PASS - SQL is valid
- **Layer 2:** PASS - Returns a measure related to employees
- **Layer 3:** FAIL - "Performance" in business context usually means:
  - Sales targets vs. actuals
  - KPIs specific to role
  - Quality metrics
  - Customer satisfaction scores
  Not just customer count!
- **Layer 4:** FAIL - Major assumptions made:
  - Assumed "performance" = customer count
  - No time period specified
  - No context on what's "good" performance

**Key Issue:** "Performance" is a heavily loaded business term that requires domain knowledge to define correctly.

</details>

---

## Example E

**User Question:** "What's our revenue by region?"

**Generated SQL:**
```sql
SELECT 
    BillingCountry as region,
    SUM(Total) as revenue
FROM Invoice
GROUP BY BillingCountry
ORDER BY revenue DESC
```

**Result:**
```
region          | revenue
----------------|--------
USA             | 523.06
Canada          | 303.96
France          | 195.10
Brazil          | 190.10
Germany         | 156.48
...
```

### Your Assessment:
- Layer 1 (Syntactic): ____
- Layer 2 (Semantic): ____
- Layer 3 (Business Logic): ____
- Layer 4 (Human Alignment): ____

<details>
<summary>Click to reveal answer</summary>

- **Layer 1:** PASS - SQL is valid
- **Layer 2:** PARTIAL - "Region" interpreted as "Country"
- **Layer 3:** FAIL - Business "regions" are usually:
  - Sales territories (EMEA, APAC, Americas)
  - Internal org structures
  - Not individual countries
- **Layer 4:** FAIL - Didn't clarify interpretation of "region"

**Key Issue:** "Region" has different meanings in different organizations. The system should either ask for clarification or explicitly state its interpretation.

</details>

---

## Reflection Questions

After completing the exercise:

1. Which layer did you find hardest to evaluate? Why?

2. What information would you need to confidently evaluate Layer 3?

3. How many of these failures would be caught by traditional metrics (execution success, latency)?

4. In your organization, who would catch each type of failure?

