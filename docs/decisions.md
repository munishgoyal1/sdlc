# Decision log

One short entry per real choice, including the ones that turned out wrong.

## 1. Call the model API directly, with no agent framework

**Why:** the goal is to understand and control the loop, the stop conditions and the context. A
framework would hide exactly those parts.
**Cost:** we write and test things a framework would give us.
**Revisit when:** we are maintaining plumbing that teaches us nothing.

## 2. The agent depends on a `Model` protocol, not on the vendor client

**Why:** the loop can be tested with a scripted fake, quickly and for free.
**Cost:** fake-model tests prove the loop is correct, not that the agent is any good. That needs
evals, in stage 3.

## Template

**Decision / Why / Cost / Revisit when / What actually happened**
