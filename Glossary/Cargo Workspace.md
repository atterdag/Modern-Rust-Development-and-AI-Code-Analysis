---
aliases:
  - "Cargo workspaces"
domain: "Compilation, Cargo Toolchain, and Workspaces"
tags:
  - glossary
---

# Cargo Workspace

- **Definition**: A Cargo configuration feature allowing multiple related packages (crates) to be developed, built, and tested together in a single coordinated repository.
- **Mechanical Reality**: Governed by a root `Cargo.toml` file containing a `[workspace]` table. All member crates share a single unified `Cargo.lock` file, a single target compilation directory (`/target`), and uniform dependency resolution.
- **Architectural Context**: Enforces strict boundary separation in clean enterprise architectures, separating domain logic from external HTTP or database drivers.
- **Curriculum Reference**: [[Chapter 4 - Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling|Chapter 4]], [[Chapter 6 - Architectural Introspection and Living Documentation from Code|Chapter 6]], [[Chapter 13 - Architectural Compliance and Automated Solution Verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
