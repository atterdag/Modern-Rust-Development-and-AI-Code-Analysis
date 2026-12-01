---
aliases:
  - "Poll Enum (Ready vs Pending)"
  - "Poll::Ready"
  - "Poll::Pending"
description: "The return type of Future::poll."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[Future Trait]]"
related:
  - "[[Pinning]]"
  - "[[Tokio Runtime]]"
tags:
  - "glossary"
---

# `Poll` Enum (`Ready` vs `Pending`)

- **Definition**: The return type of `Future::poll`.
    - `Poll::Ready(val)`: Computation has completed, yielding the output.
    - `Poll::Pending`: Computation is blocked waiting for external I/O or timers.
- **Mechanical Reality**: When returning `Pending`, the future registers the execution context's `Waker` with the underlying OS event mechanism (e.g., Linux `epoll`).
- **Architectural Context**: Foundation of non-blocking reactor/proactor execution patterns.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
