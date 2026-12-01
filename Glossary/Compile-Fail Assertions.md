---
aliases:
  - "Compile-Fail Assertions (compile_fail)"
  - "compile_fail"
  - "compile-fail"
domain: "Architectural Introspection and Living Documentation"
tags:
  - glossary
---

# Compile-Fail Assertions (`compile_fail`)

- **Definition**: A documentation testing attribute (` ```compile_fail `) instructing the test runner that the enclosed code snippet _must fail to compile_.
- **Mechanical Reality**: Verifies that type system bounds, lifetime restrictions, and privacy rules correctly reject illegal operations. If the snippet compiles successfully, the test fails.
- **Architectural Context**: Tests that architectural constraints (e.g., attempting to construct an unverified domain entity or mutating a shared borrow) are actively prevented by the compiler.
- **Curriculum Reference**: [[Chapter 6 - Architectural Introspection and Living Documentation from Code|Chapter 6]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
