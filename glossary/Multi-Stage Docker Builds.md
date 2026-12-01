---
aliases:
  - "Multi-Stage Docker Builds & cargo-chef"
  - "multi-stage build"
  - "multi-stage builds"
  - "cargo-chef"
description: "An optimization technique for container builds that separates dependency compilation from application code compilation to maximize Docker layer caching."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 6
part_title: "Hardened Packaging, Containerization & Production Operations"
introduced_in: "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
chapters:
  - "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
prerequisites:
  - "[[Cargo Workspace]]"
related:
  - "[[Distroless Container Images]]"
  - "[[Target Triples and Static Compilation]]"
tags:
  - "glossary"
---

# Multi-Stage Docker Builds & `cargo-chef`

- **Definition**: An optimization technique for container builds that separates dependency compilation from application code compilation to maximize Docker layer caching.
- **Mechanical Reality**: `cargo-chef` inspects the workspace, generates a "recipe" manifest containing only dependency declarations, and compiles all external crates in an isolated Docker layer. Subsequent changes to application source code rebuild only internal crates in seconds rather than recompiling dependencies from scratch.
- **Architectural Context**: Reduces continuous integration container build durations from fifteen minutes down to thirty seconds.
- **Curriculum Reference**: [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
