---
aliases:
  - "Coherence and the Orphan Rule"
  - "trait coherence"
description: "A compiler invariant ensuring that there is only ever a single, unambiguous implementation of a trait for any given concrete type across an entire dependency tree."
type: "glossary-term"
domain: "Type System, Traits, and Polymorphism"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
chapters:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
prerequisites:
  - "[[Traits]]"
related:
  - "[[Newtype Pattern]]"
tags:
  - "glossary"
---

# Coherence and the Orphan Rule

- **Definition**: A compiler invariant ensuring that there is only ever a single, unambiguous implementation of a trait for any given concrete type across an entire dependency tree.
- **Mechanical Reality**: You can implement a trait for a type only if _either_ the trait _or_ the target type is defined within the local crate. Implementing a foreign trait for a foreign type (e.g., implementing `serde::Serialize` for `chrono::DateTime` in your own crate) is rejected by the compiler.
- **Architectural Context**: Enforces crate encapsulation. Bypassed safely using the **Newtype pattern** to wrap foreign types in local structs.
- **Curriculum Reference**: [[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]], [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
