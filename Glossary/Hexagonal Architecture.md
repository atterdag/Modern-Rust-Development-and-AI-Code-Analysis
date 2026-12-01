---
aliases:
  - "Clean / Hexagonal Architecture (Ports and Adapters)"
  - "Clean Architecture"
  - "Ports and Adapters"
  - "hexagonal"
domain: "Network Protocols, Clean Architecture, and REST Services"
tags:
  - glossary
---

# Clean / Hexagonal Architecture (Ports and Adapters)

- **Definition**: An architectural design pattern that isolates core domain entities and business rules from external technology concerns (HTTP frameworks, database engines, messaging brokers).
- **Mechanical Reality**: Domain logic communicates through abstract Rust traits (_Ports_). Infrastructure layers (Axum, SQLx, rdkafka) provide concrete implementations (_Adapters_). Dependencies point inward toward the domain; domain crates never depend on infrastructure crates.
- **Architectural Context**: Allows swapping PostgreSQL for MongoDB or Axum for a native desktop GUI without modifying core calculation or compliance verification logic.
- **Curriculum Reference**: [[Chapter 7 - Production REST API Architecture with Axum|Chapter 7]], [[Chapter 8 - Relational Persistence with PostgreSQL and SQLx|Chapter 8]], [[Chapter 13 - Architectural Compliance and Automated Solution Verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
