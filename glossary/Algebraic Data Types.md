---
aliases:
  - "Algebraic Data Types (ADT)"
  - "algebraic data type"
  - "ADT"
  - "ADTs"
description: "A type system feature where complex types are formed by combining other types via Product types (tuples, structs) and Sum types (tagged unions, enums)."
type: "glossary-term"
domain: "Domain Modeling and Idiomatic Design Patterns"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
prerequisites: []
related:
  - "[[Tagged Unions]]"
  - "[[Pattern Matching]]"
  - "[[Option and Result]]"
tags:
  - "glossary"
---

# Algebraic Data Types (ADT)

- **Definition**: A type system feature where complex types are formed by combining other types via Product types (tuples, structs) and Sum types (tagged unions, enums).
- **Mechanical Reality**: Product types represent logical AND (a struct contains field A _and_ field B). Sum types represent logical OR (an enum contains variant A _or_ variant B), stored in a contiguous memory block sized to fit the largest variant plus a discriminant byte.
- **Architectural Context**: Enables domain models to make invalid business states completely unrepresentable at compile time.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
