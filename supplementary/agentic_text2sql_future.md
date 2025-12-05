# The Agentic Future: How Agents Change Text2SQL Evaluation

**Supplementary Material** - Use when audience asks about agents or future directions

*Emerging research and practical implications*

---

## When to Use This

- ✅ Someone asks "What about LLM agents?"
- ✅ Discussion moves toward future/advanced approaches
- ✅ Part 4 Q&A if time permits
- ✅ Audience includes ML engineers interested in advanced approaches

**Duration:** 5-10 minutes

---

## From Single-Shot to Agentic

### Traditional Text2SQL (What We've Discussed)

```
User Question → LLM → SQL → Execute → Result
```

**Single pass:** One prompt, one response, done.

### Agentic Text2SQL (Emerging Approach)

```
User Question 
    ↓
[Schema Discovery Agent] → Finds relevant tables
    ↓
[Query Planning Agent] → Breaks down complex question
    ↓
[SQL Generation Agent] → Writes SQL for each sub-question
    ↓
[Validation Agent] → Checks syntax, schema, logic
    ↓
[Self-Correction Loop] → Fixes errors, retries
    ↓
[Result Synthesis Agent] → Combines answers
    ↓
Final Response
```

---

## Why Agents? The Promise

### Problem: Complex Queries Fail

Single-shot Text2SQL struggles with:
- Multi-hop reasoning ("Show me customers who bought products from suppliers in Asia")
- Aggregations over aggregations
- Questions requiring multiple tables
- Ambiguous questions needing clarification

### Agent Solution: Divide and Conquer

Research shows (Bosch, 2025):
> "Divide-and-Conquer prompting consistently enhances performance for both general-purpose and reasoning-focused LLMs."

**Breaking down complex queries** into simpler sub-queries improves accuracy.

---

## New Evaluation Challenges with Agents

### Challenge 1: Multi-Step Reasoning Evaluation

**Single-shot:** Evaluate final SQL once.

**Agentic:** Must evaluate:
- Each intermediate step
- Whether decomposition was correct
- Whether steps were combined correctly

**New metric needed:** Step-wise accuracy, not just final accuracy.

### Challenge 2: Tool Use Verification

Agents use tools:
- Schema lookup tools
- Query execution tools
- Validation tools

**New questions:**
- Did the agent use the right tool?
- Did it interpret tool outputs correctly?
- Did it know when to stop?

### Challenge 3: Self-Correction Loops

Agents can retry:
```
Generate SQL → Execute → Error → Reflect → Regenerate → Execute → Success
```

**Evaluation questions:**
- How many retries is acceptable?
- Did self-correction improve or introduce new errors?
- Is the agent catching errors or just guessing differently?

### Challenge 4: State and Context Tracking

In multi-turn conversations:
- Agent must remember previous queries
- Context affects interpretation
- State can become corrupted

**New failure mode:** Agent "forgets" context mid-conversation.

---

## Research Findings

### Test-Time Scaling (Bosch Research, 2025)

*"Rethinking Agentic Workflows: Evaluating Inference-Based Test-Time Scaling Strategies"*

Key findings:
- **Divide-and-Conquer prompting helps** consistently
- **Few-shot demonstrations help** consistently
- **Extra workflow steps yield mixed results** - more agents ≠ better
- **Base model choice is critical** - agents amplify model strengths AND weaknesses

> "The choice of base model is crucial in balancing accuracy, efficiency, and complexity."

### Self-Correction Research

Early findings suggest:
- Self-correction helps when error feedback is clear
- Self-correction can hurt when model is uncertain
- "Confident but wrong" models don't self-correct well

---

## Mapping to Our 4-Layer Framework

| Layer | Single-Shot Challenge | Agentic Challenge |
|-------|----------------------|-------------------|
| **1. Syntactic** | SQL validity | Each step's validity + tool use correctness |
| **2. Semantic** | Query logic | Decomposition logic + combination logic |
| **3. Business** | Business rules | Rules at each step + cross-step consistency |
| **4. Human** | Intent matching | Multi-turn intent tracking + clarification handling |

**Key insight:** Agents don't eliminate evaluation layers - they multiply them.

---

## Practical Implications

### For Your Systems Today

If you're considering agents:

1. **Start with single-shot evaluation first**
   - Get the basics right before adding complexity
   - You need to evaluate each component an agent uses

2. **Add agents for specific failure modes**
   - Complex queries that consistently fail
   - Questions requiring table discovery
   - Multi-step analytical questions

3. **Plan for increased evaluation complexity**
   - Each agent step needs evaluation
   - Interaction between steps needs evaluation
   - Self-correction needs its own metrics

### What NOT to Do

❌ **Don't assume agents solve evaluation**
> Agents can be confidently wrong across multiple steps

❌ **Don't add agents without evaluation infrastructure**
> You'll have no visibility into where things fail

❌ **Don't trust self-correction blindly**
> Self-correction can introduce new errors

---



## Discussion Questions (if time)

1. "If an agent takes 5 steps to answer a query, and step 3 is wrong, is the final answer trustworthy?"

2. "Self-correction sounds great, but how do you evaluate if the correction made things better or worse?"

3. "Agents add latency. Is 10 seconds for a correct answer better than 1 second for a potentially wrong answer?"

4. "Who evaluates the evaluator? If an agent uses another LLM to validate, how do you validate the validator?"

---

## Summary

### Agents are promising but not a silver bullet

**What agents help with:**
- Complex, multi-step queries
- Questions requiring exploration
- Self-correction for clear errors

**What agents don't solve:**
- Business logic (still need domain knowledge)
- Human alignment (still need to understand intent)
- Evaluation (actually makes it harder)

### The evaluation challenge grows, not shrinks

> "Moving from single-shot to agentic increases the surface area for failure - and the surface area you need to evaluate."

---

## Resources for Further Exploration

**Research:**
- "Rethinking Agentic Workflows" (Bosch, 2025): arxiv.org/abs/2510.10885
- "Think2SQL: Reinforcing LLM Reasoning": arxiv.org/abs/2504.15077

**Frameworks (for building, not specific to evaluation):**
- LangChain SQL Agent
- LlamaIndex Query Engine
- AutoGen for multi-agent systems

---



