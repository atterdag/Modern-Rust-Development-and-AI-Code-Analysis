---
aliases:
  - "associated type"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Associated Types

- **Definition**: Type aliases declared within a trait definition that allow implementors to specify concrete input or output types associated with that implementation.
- **Mechanical Reality**: Replaces generic parameter explosion (`trait Iterator<Item>` vs `trait Iterator { type Item; }`). An implementation block specifies exactly one associated type, eliminating ambiguity during type inference.
- **Architectural Context**: Used in foundational abstractions like `std::iter::Iterator`, `tower::Service`, and custom stream decoders.
- **Curriculum Reference**: [[chapter_3_traits,_generics,_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
