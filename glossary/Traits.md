---
aliases:
  - "trait"
description: "Abstract behavioral contracts defining a set of methods that concrete types must implement. Rust replaces object-oriented class inheritance with trait implementation blocks (impl Trait for Type)."
type: "glossary-term"
domain: "Type System, Traits, and Polymorphism"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
prerequisites: []
related:
  - "[[Trait Bounds]]"
  - "[[Trait Objects]]"
  - "[[Orphan Rule]]"
tags:
  - "glossary"
---

# Traits

- **Definition**: Abstract behavioral contracts defining a set of methods that concrete types must implement. Rust replaces object-oriented class inheritance with trait implementation blocks (`impl Trait for Type`).
- **Mechanical Reality**: Traits decouple interface from state. Types contain pure data fields; implementation blocks define the methods operating on that data.
- **Architectural Context**: Core building block of hexagonal architecture ports, serialization interfaces, and extensible stream processors.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
