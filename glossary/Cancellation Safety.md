---
aliases:
  - "cancellation safe"
  - "cancel-safe"
  - "cancel safety"
description: "A property of an asynchronous operation indicating whether dropping its future midway through execution leaves the underlying system in a valid, consistent state."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
prerequisites:
  - "[[Future Trait]]"
  - "[[RAII and Drop]]"
related:
  - "[[Tokio Runtime]]"
  - "[[Bounded vs Unbounded Channels]]"
tags:
  - "glossary"
---

# Cancellation Safety

- **Definition**: A property of an asynchronous operation indicating whether dropping its future midway through execution leaves the underlying system in a valid, consistent state.
- **Mechanical Reality**: In Rust, dropping a future cancels it immediately because its state machine is destroyed. If an async function performs a read from a socket, pauses at an `.await`, and is subsequently dropped by a `tokio::select!` timeout branch, any unbuffered bytes read prior to the pause are permanently lost.
- **Architectural Context**: Vital when designing timeout wrappers, transactional rollbacks, and Kafka consumer commit loops.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
