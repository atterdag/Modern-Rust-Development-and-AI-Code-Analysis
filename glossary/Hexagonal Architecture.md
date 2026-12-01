---
aliases:
  - "Clean / Hexagonal Architecture (Ports and Adapters)"
  - "Clean Architecture"
  - "Ports and Adapters"
  - "hexagonal"
description: "An architectural design pattern that isolates core domain entities and business rules from external technology concerns (HTTP frameworks, database engines, messaging brokers)."
type: "glossary-term"
domain: "Network Protocols, Clean Architecture, and REST Services"
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
introduced_in: "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
chapters:
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
  - "[[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]]"
prerequisites:
  - "[[Traits]]"
  - "[[Cargo Workspace]]"
related:
  - "[[Extractor Pattern]]"
  - "[[Newtype Pattern]]"
tags:
  - "glossary"
---

# Clean / Hexagonal Architecture (Ports and Adapters)

- **Definition**: An architectural design pattern that isolates core domain entities and business rules from external technology concerns (HTTP frameworks, database engines, messaging brokers).
- **Mechanical Reality**: Domain logic communicates through abstract Rust traits (_Ports_). Infrastructure layers (Axum, SQLx, rdkafka) provide concrete implementations (_Adapters_). Dependencies point inward toward the domain; domain crates never depend on infrastructure crates.
- **Architectural Context**: Allows swapping PostgreSQL for MongoDB or Axum for a native desktop GUI without modifying core calculation or compliance verification logic.
- **Curriculum Reference**: [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]], [[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]], [[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Network Protocols, Clean Architecture, and REST Services_
