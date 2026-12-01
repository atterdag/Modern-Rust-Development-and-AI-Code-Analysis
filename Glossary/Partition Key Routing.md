---
aliases:
  - "partition key"
  - "partition keys"
domain: "Event-Driven Streaming and Messaging"
tags:
  - glossary
---

# Partition Key Routing

- **Definition**: The technique of attaching a deterministic key (e.g., `TenantId` or `DeviceId`) to an outgoing event to control its target partition within a topic.
- **Mechanical Reality**: The Kafka client calculates a hash of the key (typically murmur2) modulo the total partition count. All messages sharing the same key land on the exact same partition in strict temporal order.
- **Architectural Context**: Enforces sequential consistency for sensor events originating from the same device while distributing workloads across independent consumer threads.
- **Curriculum Reference**: [[Chapter 10 - Event-Driven Streaming with Apache Kafka|Chapter 10]].

Part of [[Master Systems Architecture Glossary]] → _Event-Driven Streaming and Messaging_
