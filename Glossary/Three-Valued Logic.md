---
aliases:
  - "ternary logic"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
tags:
  - glossary
---

# Three-Valued Logic

- **Definition**: A logical system extending boolean values (`true`, `false`) with a third state: `null` (unknown or undefined).
- **Mechanical Reality**: Logical operations follow Kleene logic tables (e.g., `true AND null = null`, `false AND null = false`, `true OR null = true`). Comparisons against `null` evaluate to `null` rather than panicking.
- **Architectural Context**: Enforces formal regulatory compliance where missing sensor telemetry must be handled explicitly as unknown rather than implicitly assumed false.
- **Curriculum Reference**: [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]], [[Chapter 12 - Executing Decision Model and Notation (DMN) Decision Tables|Chapter 12]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
