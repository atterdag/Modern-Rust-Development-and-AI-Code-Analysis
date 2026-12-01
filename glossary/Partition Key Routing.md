---
aliases:
  - "partition key"
  - "partition keys"
description: "The technique of attaching a deterministic key (e.g., TenantId or DeviceId) to an outgoing event to control its target partition within a topic."
type: "glossary-term"
domain: "Event-Driven Streaming and Messaging"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
chapters:
  - "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
prerequisites:
  - "[[Newtype Pattern]]"
related:
  - "[[Cooperative-Sticky Rebalance]]"
  - "[[Producer Idempotence]]"
tags:
  - "glossary"
---

# Partition Key Routing

- **Definition**: The technique of attaching a deterministic key (e.g., `TenantId` or `DeviceId`) to an outgoing event to control its target partition within a topic.
- **Mechanical Reality**: The Kafka client calculates a hash of the key (typically murmur2) modulo the total partition count. All messages sharing the same key land on the exact same partition in strict temporal order.
- **Architectural Context**: Enforces sequential consistency for sensor events originating from the same device while distributing workloads across independent consumer threads.
- **Curriculum Reference**: [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
