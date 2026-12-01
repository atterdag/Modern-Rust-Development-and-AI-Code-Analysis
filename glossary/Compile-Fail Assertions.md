---
aliases:
  - "Compile-Fail Assertions (compile_fail)"
  - "compile_fail"
  - "compile-fail"
description: "A documentation testing attribute ( compilefail `) instructing the test runner that the enclosed code snippet must fail to compile_."
type: "glossary-term"
domain: "Architectural Introspection and Living Documentation"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
chapters:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
prerequisites:
  - "[[Doc-Tests]]"
related:
  - "[[Type-State Pattern]]"
  - "[[Living Documentation]]"
tags:
  - "glossary"
---

# Compile-Fail Assertions (`compile_fail`)

- **Definition**: A documentation testing attribute (` ```compile_fail `) instructing the test runner that the enclosed code snippet _must fail to compile_.
- **Mechanical Reality**: Verifies that type system bounds, lifetime restrictions, and privacy rules correctly reject illegal operations. If the snippet compiles successfully, the test fails.
- **Architectural Context**: Tests that architectural constraints (e.g., attempting to construct an unverified domain entity or mutating a shared borrow) are actively prevented by the compiler.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
