---
aliases:
  - "Path Patching ([patch.crates-io])"
  - "patch.crates-io"
  - "[patch.crates-io]"
description: "A Cargo manifest directive that redirects external dependency lookups to local disk directories or internal Git repositories."
type: "glossary-term"
domain: "Compilation, Cargo Toolchain, and Workspaces"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
chapters:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
prerequisites:
  - "[[Cargo Workspace]]"
related:
  - "[[Workspace Inheritance]]"
tags:
  - "glossary"
---

# Path Patching (`[patch.crates-io]`)

- **Definition**: A Cargo manifest directive that redirects external dependency lookups to local disk directories or internal Git repositories.
- **Mechanical Reality**: During dependency resolution, Cargo overrides the registry package index with the local source tree, rebuilding dependent crates against local code modifications without requiring temporary registry publishes.
- **Architectural Context**: Accelerates multi-repo integration, debugging of upstream open-source crates, and local verification of shared corporate frameworks.
- **Curriculum Reference**: [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
