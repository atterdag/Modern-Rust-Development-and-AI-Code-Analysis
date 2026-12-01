---
aliases:
  - "moved value"
domain: "Memory Representation, Ownership, and Lifetimes"
tags:
  - glossary
---

# Move Semantics

- **Definition**: The compile-time transfer of ownership from one identifier or storage slot to another. When a binding is passed by value into a function or assigned to a new variable, the destination assumes exclusive ownership of the underlying allocation, and the source binding becomes unreadable.
- **Mechanical Reality**: Performed via a bitwise memory copy (`memcpy`) of the stack-allocated header. No heap reallocations or deep data copies occur. The compiler marks the source variable as uninitialized in its internal Move Path table.
- **Architectural Context**: Used extensively in message queues, channel senders, and state machine transitions where exclusive resource handover is mandatory.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_4_cargo_workspaces,_multi-crate_monorepos,_and_domain_modeling|Chapter 4]], [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
