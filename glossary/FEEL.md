---
aliases:
  - "Friendly Enough Expression Language (FEEL)"
  - "Friendly Enough Expression Language"
description: "A standard expression language defined in the OMG DMN specification, designed for business rule authoring with side-effect-free, declarative syntax."
type: "glossary-term"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
introduced_in: "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
chapters:
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
  - "[[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]]"
  - "[[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]]"
prerequisites: []
related:
  - "[[DMN]]"
  - "[[Three-Valued Logic]]"
  - "[[Parser Combinators]]"
tags:
  - "glossary"
---

# Friendly Enough Expression Language (FEEL)

- **Definition**: A standard expression language defined in the OMG DMN specification, designed for business rule authoring with side-effect-free, declarative syntax.
- **Mechanical Reality**: Features rich native support for interval comparisons (`[20..50)`), date-time arithmetic, list projections, and ternary logic without imperative control loops.
- **Architectural Context**: Evaluates runtime telemetry values against formal business rules and compliance policies within the `feel-engine` crate.
- **Curriculum Reference**: [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]], [[chapter_12_executing_decision_model_and_notation_dmn_decision_tables|Chapter 12]], [[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
