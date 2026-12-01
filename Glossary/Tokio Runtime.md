---
aliases:
  - "Tokio Runtime & Work-Stealing Scheduler"
  - "Tokio"
  - "work-stealing scheduler"
  - "work stealing"
domain: "Concurrency Primitives and Asynchronous Runtime Mechanics"
tags:
  - glossary
---

# Tokio Runtime & Work-Stealing Scheduler

- **Definition**: An asynchronous event-driven runtime providing multi-threaded cooperative scheduling, non-blocking I/O drivers, and timers.
- **Mechanical Reality**: Tokio allocates a fixed pool of OS worker threads (matching the CPU core count). Each worker thread maintains a local run-queue of spawned tasks. When a worker exhausts its local queue, it "steals" tasks from the queues of other workers, maximizing multi-core CPU utilization without global lock contention.
- **Architectural Context**: The asynchronous backbone powering our REST services, Kafka ingestion pipelines, and MongoDB database clients.
- **Curriculum Reference**: [[Chapter 5 - Concurrency Foundations and Asynchronous Runtime Mechanics|Chapter 5]], [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Concurrency Primitives and Asynchronous Runtime Mechanics_
