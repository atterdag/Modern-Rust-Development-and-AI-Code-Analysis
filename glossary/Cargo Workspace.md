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
- **Curriculum Reference**: [[chapter_4_cargo_workspaces,_multi-crate_monorepos,_and_domain_modeling|Chapter 4]], [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_13_architectural_compliance_and_automated_solution_verification|Chapter 13]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
