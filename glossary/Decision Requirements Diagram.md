---
aliases:
  - "Decision Requirements Diagram (DRD) / Decision Requirements Graph (DRG)"
  - "DRD"
  - "DRG"
  - "Decision Requirements Graph"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
tags:
  - glossary
---

# Decision Requirements Diagram (DRD) / Decision Requirements Graph (DRG)

- **Definition**: A directed graph modeling dependencies between interrelated decision tables, input data nodes, and business knowledge models.
- **Mechanical Reality**: Executed via **Topological Sorting** (Kahn's Algorithm). Cycle detection algorithms verify that decisions form a Directed Acyclic Graph (DAG) before evaluation.
- **Architectural Context**: Orchestrates multi-stage compliance decisions where downstream governance policies consume intermediate calculations.
- **Curriculum Reference**: [[chapter_12_executing_decision_model_and_notation_(dmn)_decision_tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
