---
aliases:
  - "Target Triples and Static Compilation (musl vs glibc)"
  - "target triple"
  - "target triples"
  - "static compilation"
  - "statically linked"
  - "musl"
description: "A string identifier defining the target architecture, vendor, operating system, and ABI environment (e.g., x8664-unknown-linux-musl vs x8664-unknown-linux-gnu)."
type: "glossary-term"
domain: "Compilation, Cargo Toolchain, and Workspaces"
part: 6
part_title: "Hardened Packaging, Containerization & Production Operations"
introduced_in: "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
chapters:
  - "[[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]]"
  - "[[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]]"
prerequisites: []
related:
  - "[[Distroless Container Images]]"
  - "[[Flatpak and AppImage]]"
  - "[[WebAssembly]]"
tags:
  - "glossary"
---

# Target Triples and Static Compilation (`musl` vs `glibc`)

- **Definition**: A string identifier defining the target architecture, vendor, operating system, and ABI environment (e.g., `x86_64-unknown-linux-musl` vs `x86_64-unknown-linux-gnu`).
- **Mechanical Reality**:
    - `glibc` (`gnu`): Dynamically links against the host system's GNU C library. Binaries fail to launch if the host kernel contains an older glibc version.
    - `musl`: A lightweight, clean C library that compiles into self-contained, statically linked binaries with zero runtime dynamic library dependencies (`libc.so`).
- **Architectural Context**: Required to build zero-dependency binaries that execute inside minimal `scratch` or Google Distroless container images.
- **Curriculum Reference**: [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]], [[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
