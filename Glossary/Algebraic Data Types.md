---
aliases:
  - "Algebraic Data Types (ADT)"
  - "algebraic data type"
  - "ADT"
  - "ADTs"
domain: "Domain Modeling and Idiomatic Design Patterns"
tags:
  - glossary
---

# Algebraic Data Types (ADT)

- **Definition**: A type system feature where complex types are formed by combining other types via Product types (tuples, structs) and Sum types (tagged unions, enums).
- **Mechanical Reality**: Product types represent logical AND (a struct contains field A _and_ field B). Sum types represent logical OR (an enum contains variant A _or_ variant B), stored in a contiguous memory block sized to fit the largest variant plus a discriminant byte.
- **Architectural Context**: Enables domain models to make invalid business states completely unrepresentable at compile time.
- **Curriculum Reference**: [[Chapter 0 - Paradigm Shift|Chapter 0]], [[Chapter 1 - Getting Started with Rust Development|Chapter 1]], [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]].

Part of [[Master Systems Architecture Glossary]] → _Domain Modeling and Idiomatic Design Patterns_
