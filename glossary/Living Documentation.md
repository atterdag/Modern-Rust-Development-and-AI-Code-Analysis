---
aliases: []
description: "An architectural practice where documentation is extracted, tested, and verified directly against source code during compilation, eliminating divergence between written design and deployed software."
type: "glossary-term"
domain: "Architectural Introspection and Living Documentation"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
chapters:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
  - "[[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]]"
prerequisites:
  - "[[Doc-Tests]]"
related:
  - "[[Compile-Fail Assertions]]"
  - "[[Abstract Syntax Tree]]"
  - "[[Software Bill of Materials]]"
tags:
  - "glossary"
---

# Living Documentation

- **Definition**: An architectural practice where documentation is extracted, tested, and verified directly against source code during compilation, eliminating divergence between written design and deployed software.
- **Mechanical Reality**: Uses compiler attributes, AST reflection, and doc-tests. Outdated examples fail compilation during CI.
- **Architectural Context**: Used to generate living system interaction topologies, OpenAPI contracts, and verified compliance guarantees.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
