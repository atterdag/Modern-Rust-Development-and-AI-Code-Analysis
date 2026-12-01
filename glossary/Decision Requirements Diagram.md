---
aliases:
  - "Decision Requirements Diagram (DRD) / Decision Requirements Graph (DRG)"
  - "DRD"
  - "DRG"
  - "Decision Requirements Graph"
description: "A directed graph modeling dependencies between interrelated decision tables, input data nodes, and business knowledge models."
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
  - "[[Hit Policy]]"
  - "[[FEEL]]"
tags:
  - "glossary"
---

# Decision Requirements Diagram (DRD) / Decision Requirements Graph (DRG)

- **Definition**: A directed graph modeling dependencies between interrelated decision tables, input data nodes, and business knowledge models.
- **Mechanical Reality**: Executed via **Topological Sorting** (Kahn's Algorithm). Cycle detection algorithms verify that decisions form a Directed Acyclic Graph (DAG) before evaluation.
- **Architectural Context**: Orchestrates multi-stage compliance decisions where downstream governance policies consume intermediate calculations.
- **Curriculum Reference**: [[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
