---
aliases:
  - "Poison Pill and Dead-Letter Queue (DLQ)"
  - "DLQ"
  - "dead letter queue"
  - "poison pill"
  - "poison message"
description: "A queue that isolates poison-pill messages, which repeatedly fail processing, so the consumer can continue."
type: "glossary-term"
domain: "Event-Driven Streaming and Messaging"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
chapters:
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
prerequisites:
  - "[[Partition Key Routing]]"
related:
  - "[[Producer Idempotence]]"
  - "[[Bounded vs Unbounded Channels]]"
tags:
  - "glossary"
---

# Poison Pill and Dead-Letter Queue (DLQ)

- **Definition**:
    - _Poison Pill_: A malformed, corrupted, or unparsable message that causes consumer parsing logic to fail repeatedly upon ingestion.
    - _Dead-Letter Queue_: A designated quarantine topic where unprocessable messages are redirected after exceeding retry limits.
- **Mechanical Reality**: When parsing fails, the consumer isolates the raw payload, wraps it with error diagnostic headers, forwards it to the DLQ topic, and commits the source partition offset, preventing consumer loop stalls.
- **Architectural Context**: Guarantees pipeline availability and fault tolerance in high-throughput enterprise event streams.
- **Curriculum Reference**: [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
