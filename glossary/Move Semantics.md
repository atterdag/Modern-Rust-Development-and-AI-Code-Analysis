---
aliases:
  - "moved value"
description: "The compile-time transfer of ownership from one identifier or storage slot to another. When a binding is passed by value into a function or assigned to a new variable, the destination assumes exclusive ownership of the underlying allocation, and the source binding becomes unreadable."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
chapters:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[Affine Type System]]"
related:
  - "[[Copy Trait]]"
  - "[[Clone Trait]]"
  - "[[RAII and Drop]]"
tags:
  - "glossary"
---

# Move Semantics

- **Definition**: The compile-time transfer of ownership from one identifier or storage slot to another. When a binding is passed by value into a function or assigned to a new variable, the destination assumes exclusive ownership of the underlying allocation, and the source binding becomes unreadable.
- **Mechanical Reality**: Performed via a bitwise memory copy (`memcpy`) of the stack-allocated header. No heap reallocations or deep data copies occur. The compiler marks the source variable as uninitialized in its internal Move Path table.
- **Architectural Context**: Used extensively in message queues, channel senders, and state machine transitions where exclusive resource handover is mandatory.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]], [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
