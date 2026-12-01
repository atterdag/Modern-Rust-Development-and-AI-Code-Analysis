---
aliases:
  - "Cooperative-Sticky Rebalance Protocol"
  - "cooperative-sticky"
  - "cooperative rebalancing"
description: "An advanced Kafka consumer group protocol that reassigns partitions across consumers incrementally without stopping untouched processing threads."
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
  - "[[Cancellation Safety]]"
tags:
  - "glossary"
---

# Cooperative-Sticky Rebalance Protocol

- **Definition**: An advanced Kafka consumer group protocol that reassigns partitions across consumers incrementally without stopping untouched processing threads.
- **Mechanical Reality**: Replaces legacy "eager rebalancing" (which stopped all consumers globally during any membership change). Consumers retain their existing partition assignments, migrating only the specific partitions being rebalanced.
- **Architectural Context**: Eliminates latency spikes and throughput halts in real-time streaming engines during autoscaling events.
- **Curriculum Reference**: [[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
