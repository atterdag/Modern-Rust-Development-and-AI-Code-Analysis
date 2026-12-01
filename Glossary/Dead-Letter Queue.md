---
aliases:
  - "Poison Pill and Dead-Letter Queue (DLQ)"
  - "DLQ"
  - "dead letter queue"
  - "poison pill"
  - "poison message"
domain: "Event-Driven Streaming and Messaging"
tags:
  - glossary
---

# Poison Pill and Dead-Letter Queue (DLQ)

- **Definition**:
    - _Poison Pill_: A malformed, corrupted, or unparsable message that causes consumer parsing logic to fail repeatedly upon ingestion.
    - _Dead-Letter Queue_: A designated quarantine topic where unprocessable messages are redirected after exceeding retry limits.
- **Mechanical Reality**: When parsing fails, the consumer isolates the raw payload, wraps it with error diagnostic headers, forwards it to the DLQ topic, and commits the source partition offset, preventing consumer loop stalls.
- **Architectural Context**: Guarantees pipeline availability and fault tolerance in high-throughput enterprise event streams.
- **Curriculum Reference**: [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
