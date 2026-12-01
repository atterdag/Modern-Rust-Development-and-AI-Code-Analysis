---
aliases:
  - "Cooperative-Sticky Rebalance Protocol"
  - "cooperative-sticky"
  - "cooperative rebalancing"
domain: "Event-Driven Streaming and Messaging"
tags:
  - glossary
---

# Cooperative-Sticky Rebalance Protocol

- **Definition**: An advanced Kafka consumer group protocol that reassigns partitions across consumers incrementally without stopping untouched processing threads.
- **Mechanical Reality**: Replaces legacy "eager rebalancing" (which stopped all consumers globally during any membership change). Consumers retain their existing partition assignments, migrating only the specific partitions being rebalanced.
- **Architectural Context**: Eliminates latency spikes and throughput halts in real-time streaming engines during autoscaling events.
- **Curriculum Reference**: [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
