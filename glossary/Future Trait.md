---
aliases: []
description: "The standard abstraction for asynchronous, non-blocking computation. A Future represents a value that may not have finished computing yet."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
prerequisites:
  - "[[Traits]]"
  - "[[Associated Types]]"
related:
  - "[[Poll Enum]]"
  - "[[Pinning]]"
  - "[[Tokio Runtime]]"
tags:
  - "glossary"
---

# `Future` Trait

- **Definition**: The standard abstraction for asynchronous, non-blocking computation. A `Future` represents a value that may not have finished computing yet.
- **Mechanical Reality**: Rust futures are _poll-based_ and _lazy_—they do nothing unless polled via `fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>`. This contrasts with JavaScript/Python promises, which begin executing eagerly upon creation.
- **Architectural Context**: The core building block of all non-blocking network I/O, database drivers, and timer primitives.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
