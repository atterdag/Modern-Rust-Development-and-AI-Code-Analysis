---
aliases:
  - "hit policies"
description: "The algorithmic strategy governing how rule evaluation results are aggregated when multiple rules within a DMN decision table match the input conditions."
type: "glossary-term"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
introduced_in: "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
chapters:
  - "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
prerequisites:
  - "[[DMN]]"
related:
  - "[[Decision Requirements Diagram]]"
  - "[[FEEL]]"
tags:
  - "glossary"
---

# Hit Policy

- **Definition**: The algorithmic strategy governing how rule evaluation results are aggregated when multiple rules within a DMN decision table match the input conditions.
- **Mechanical Reality**:
    - _Single-Hit Policies_:
        - `Unique (U)`: Exactly one rule may match; multiple matches trigger an evaluation failure.
        - `First (F)`: Returns the output of the first matching rule in table order.
        - `Priority (P)`: Returns the matching rule whose output possesses the highest defined priority.
    - _Multi-Hit Policies_:
        - `Collect (C)`: Aggregates all matching rule outputs into an array (optionally applying operators: sum `C+`, count `C#`, min `C<`, max `C>`).
        - `Rule Order (R)`: Returns all matching outputs sorted in the order rules appear in the table.
- **Architectural Context**: Defines deterministic governance logic for compliance auditing, threat scoring, and alert routing.
- **Curriculum Reference**: [[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
