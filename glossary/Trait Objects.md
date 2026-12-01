---
aliases:
  - "Trait Objects (dyn Trait and Dynamic Dispatch)"
  - "trait object"
  - "dynamic dispatch"
  - "dyn Trait"
  - "vtable"
description: "A mechanism enabling runtime polymorphism by abstracting multiple heterogeneous types behind a single pointer type (e.g., Box<dyn LogSource> or &mut dyn StorageAdapter)."
type: "glossary-term"
domain: "Type System, Traits, and Polymorphism"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
chapters:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
prerequisites:
  - "[[Traits]]"
  - "[[Dynamically Sized Types and Fat Pointers]]"
related:
  - "[[Monomorphization]]"
  - "[[Smart Pointers]]"
tags:
  - "glossary"
---

# Trait Objects (`dyn Trait` and Dynamic Dispatch)

- **Definition**: A mechanism enabling runtime polymorphism by abstracting multiple heterogeneous types behind a single pointer type (e.g., `Box<dyn LogSource>` or `&mut dyn StorageAdapter`).
- **Mechanical Reality**: Invoking a method on a trait object traverses a 16-byte fat pointer. The execution jump queries the type's `vtable` to locate the function pointer corresponding to the method, introducing a slight indirection cost and preventing function inlining.
- **Architectural Context**: Required when managing collections of mixed types (e.g., storing heterogeneous log sources or pluggable transport adapters in a single vector).
- **Curriculum Reference**: [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_15_native_linux_desktop_gui_applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
