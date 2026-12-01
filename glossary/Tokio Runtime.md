---
aliases:
  - "Tokio Runtime & Work-Stealing Scheduler"
  - "Tokio"
  - "work-stealing scheduler"
  - "work stealing"
description: "An asynchronous event-driven runtime providing multi-threaded cooperative scheduling, non-blocking I/O drivers, and timers."
type: "glossary-term"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
chapters:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
prerequisites:
  - "[[Future Trait]]"
  - "[[Marker Traits]]"
related:
  - "[[Cancellation Safety]]"
  - "[[Bounded vs Unbounded Channels]]"
tags:
  - "glossary"
---

# Tokio Runtime & Work-Stealing Scheduler

- **Definition**: An asynchronous event-driven runtime providing multi-threaded cooperative scheduling, non-blocking I/O drivers, and timers.
- **Mechanical Reality**: Tokio allocates a fixed pool of OS worker threads (matching the CPU core count). Each worker thread maintains a local run-queue of spawned tasks. When a worker exhausts its local queue, it "steals" tasks from the queues of other workers, maximizing multi-core CPU utilization without global lock contention.
- **Architectural Context**: The asynchronous backbone powering our REST services, Kafka ingestion pipelines, and MongoDB database clients.
- **Curriculum Reference**: [[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]], [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
