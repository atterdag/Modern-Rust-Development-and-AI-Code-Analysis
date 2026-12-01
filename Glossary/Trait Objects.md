---
aliases:
  - "Trait Objects (dyn Trait and Dynamic Dispatch)"
  - "trait object"
  - "dynamic dispatch"
  - "dyn Trait"
  - "vtable"
domain: "Type System, Traits, and Polymorphism"
tags:
  - glossary
---

# Trait Objects (`dyn Trait` and Dynamic Dispatch)

- **Definition**: A mechanism enabling runtime polymorphism by abstracting multiple heterogeneous types behind a single pointer type (e.g., `Box<dyn LogSource>` or `&mut dyn StorageAdapter`).
- **Mechanical Reality**: Invoking a method on a trait object traverses a 16-byte fat pointer. The execution jump queries the type's `vtable` to locate the function pointer corresponding to the method, introducing a slight indirection cost and preventing function inlining.
- **Architectural Context**: Required when managing collections of mixed types (e.g., storing heterogeneous log sources or pluggable transport adapters in a single vector).
- **Curriculum Reference**: [[Chapter 3 - Traits, Generics, and Industrial Error Architecture|Chapter 3]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 15 - Native Linux Desktop GUI Applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
