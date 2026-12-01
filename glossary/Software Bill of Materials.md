---
aliases:
  - "Software Bill of Materials (SBOM) and cargo-deny"
  - "SBOM"
  - "SBOMs"
  - "cargo-deny"
description: "Automated dependency auditing tools that validate the entire software supply chain against corporate security, licensing, and freshness standards."
type: "glossary-term"
domain: "Architectural Introspection and Living Documentation"
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
introduced_in: "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
chapters:
  - "[[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]]"
  - "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
prerequisites:
  - "[[Cargo Workspace]]"
related:
  - "[[Distroless Container Images]]"
  - "[[Living Documentation]]"
tags:
  - "glossary"
---

# Software Bill of Materials (SBOM) and `cargo-deny`

- **Definition**: Automated dependency auditing tools that validate the entire software supply chain against corporate security, licensing, and freshness standards.
- **Mechanical Reality**: Analyzes `Cargo.lock` against the National Vulnerability Database (RustSec Advisory-DB), license classification tables, and duplicate dependency graphs.
- **Architectural Context**: Embedded in continuous integration pipelines to automatically block pull requests introducing security vulnerabilities or copyleft licenses.
- **Curriculum Reference**: [[chapter_6_architectural_introspection_and_living_documentation_from_code|Chapter 6]], [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

Part of [[Master Systems Architecture Glossary]] → _Architectural Introspection and Living Documentation_
