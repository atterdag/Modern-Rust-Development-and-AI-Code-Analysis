---
aliases:
  - "Marker Traits (Send, Sync, Unpin, Sized)"
  - "marker trait"
  - "auto trait"
  - "auto-traits"
  - "Send"
  - "Sync"
  - "Unpin"
  - "Sized"
description: "Auto-traits containing zero method definitions that provide compile-time capability assertions to the compiler."
type: "glossary-term"
domain: "Type System, Traits, and Polymorphism"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
chapters:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]]"
prerequisites:
  - "[[Traits]]"
related:
  - "[[Copy Trait]]"
  - "[[Pinning]]"
  - "[[Dynamically Sized Types and Fat Pointers]]"
tags:
  - "glossary"
---

# Marker Traits (`Send`, `Sync`, `Unpin`, `Sized`)

- **Definition**: Auto-traits containing zero method definitions that provide compile-time capability assertions to the compiler.
- **Mechanical Reality**:
    - `Send`: Indicates ownership of a type can be transferred across thread boundaries safely.
    - `Sync`: Indicates references to a type (`&T`) can be shared safely across threads (`T: Sync` implies `&T: Send`).
    - `Unpin`: Indicates the type can be safely moved in memory after being pinned.
    - `Sized`: Indicates the type has a known, constant size at compile time (implemented by default for all types unless opted out via `?Sized`).
- **Architectural Context**: Underpins Rust’s "fearless concurrency" by causing compilation to fail if a thread-unsafe resource (e.g., `Rc<T>` or `*mut c_void`) attempts to cross thread boundaries in Tokio async tasks.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]], [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]].

Part of [[Master Systems Architecture Glossary]] → _Type System, Traits, and Polymorphism_
