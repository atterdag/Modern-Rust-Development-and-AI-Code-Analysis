---
aliases:
  - "ternary logic"
description: "A logical system extending boolean values (true, false) with a third state: null (unknown or undefined)."
type: "glossary-term"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
introduced_in: "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
chapters:
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
  - "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
prerequisites:
  - "[[Option and Result]]"
related:
  - "[[FEEL]]"
  - "[[DMN]]"
tags:
  - "glossary"
---

# Three-Valued Logic

- **Definition**: A logical system extending boolean values (`true`, `false`) with a third state: `null` (unknown or undefined).
- **Mechanical Reality**: Logical operations follow Kleene logic tables (e.g., `true AND null = null`, `false AND null = false`, `true OR null = true`). Comparisons against `null` evaluate to `null` rather than panicking.
- **Architectural Context**: Enforces formal regulatory compliance where missing sensor telemetry must be handled explicitly as unknown rather than implicitly assumed false.
- **Curriculum Reference**: [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]], [[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
