# Scenario A: E-Commerce Text2SQL Analytics

## Company Context

**Company:** ShopFast - Mid-size e-commerce platform
**Users:** 50,000 monthly active customers
**Products:** 10,000 SKUs across 200 categories

## The System

ShopFast has built a Text2SQL system to allow their business team to query sales data using natural language.

**Stack:**
- LLM: Claude for SQL generation
- Database: PostgreSQL data warehouse
- Users: Category managers, finance team, marketing analysts

**Current Metrics (All Green):**
- 94% query execution success rate
- Average response time: 1.2 seconds
- User satisfaction: 4.2/5 stars

## Database Schema (Simplified)

```sql
-- Core tables
orders (
    order_id, customer_id, order_date, status, 
    subtotal, shipping_cost, tax, total,
    shipping_address_country, billing_address_country
)

order_items (
    item_id, order_id, product_id, quantity, 
    unit_price, discount_applied, line_total
)

products (
    product_id, sku, name, category_id, 
    cost_price, list_price, is_active
)

customers (
    customer_id, email, signup_date, 
    customer_type, loyalty_tier, is_verified
)

returns (
    return_id, order_id, item_id, return_date,
    reason, refund_amount, status
)
```

## Business Rules (Often Undocumented)

1. **Revenue Recognition:**
   - Revenue = order total MINUS returns MINUS cancelled orders
   - Only count orders with status = 'completed' or 'shipped'
   - Exclude orders from test accounts (customer_type = 'test')

2. **Fiscal Calendar:**
   - Fiscal year starts February 1
   - Q1 = Feb-Apr, Q2 = May-Jul, Q3 = Aug-Oct, Q4 = Nov-Jan

3. **Customer Segmentation:**
   - "Active customer" = placed order in last 90 days
   - "VIP customer" = loyalty_tier IN ('gold', 'platinum')
   - "New customer" = signup_date within last 30 days

4. **Regional Definitions:**
   - "North America" = USA + Canada
   - "EMEA" = Europe + Middle East + Africa
   - "APAC" = Asia + Pacific + Australia

## Sample Failure Modes

### Failure 1: Revenue Miscalculation
**Question:** "What was our Q4 revenue?"
**Generated SQL used:** `order_date BETWEEN '2024-10-01' AND '2024-12-31'`
**Problem:** Used calendar Q4, not fiscal Q4 (should be Nov-Jan)

### Failure 2: Missing Exclusions
**Question:** "Show me total sales by category"
**Generated SQL:** Summed all orders including cancelled and test accounts
**Problem:** Overstated revenue by ~8%

### Failure 3: Wrong Metric Definition
**Question:** "How many active customers do we have?"
**Generated SQL:** Counted all customers where is_verified = true
**Problem:** "Active" means recent purchase, not verification status

---

## Your Task

**Choose ONE evaluation layer to design for this system.**

### If You Choose Layer 1 (Syntactic):
- What schema validation checks would you implement?
- How would you catch hallucinated columns/tables?
- What automated tests would run on every generated query?

### If You Choose Layer 2 (Semantic):
- How would you verify the query logic matches the question intent?
- What golden test cases would you create?
- How would you detect wrong aggregations or filters?

### If You Choose Layer 3 (Business Logic):
- How would you encode the business rules above?
- Who maintains the business rule definitions?
- How do you handle undocumented rules?

### If You Choose Layer 4 (Human Alignment):
- How would you detect ambiguous questions?
- When should the system ask for clarification?
- How would you measure if users got the answer they needed?

---

## Deliverables (5-minute presentation)

1. **Layer chosen:** Which layer and why?
2. **Metrics:** 2-3 specific metrics you would track
3. **Failure detection:** How you would catch failures before production
4. **Trade-offs:** Cost/complexity considerations

