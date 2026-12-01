---
aliases:
  - "Target Triples and Static Compilation (musl vs glibc)"
  - "target triple"
  - "target triples"
  - "static compilation"
  - "statically linked"
  - "musl"
domain: "Compilation, Cargo Toolchain, and Workspaces"
tags:
  - glossary
---

# Target Triples and Static Compilation (`musl` vs `glibc`)

- **Definition**: A string identifier defining the target architecture, vendor, operating system, and ABI environment (e.g., `x86_64-unknown-linux-musl` vs `x86_64-unknown-linux-gnu`).
- **Mechanical Reality**:
    - `glibc` (`gnu`): Dynamically links against the host system's GNU C library. Binaries fail to launch if the host kernel contains an older glibc version.
    - `musl`: A lightweight, clean C library that compiles into self-contained, statically linked binaries with zero runtime dynamic library dependencies (`libc.so`).
- **Architectural Context**: Required to build zero-dependency binaries that execute inside minimal `scratch` or Google Distroless container images.
- **Curriculum Reference**: [[Chapter 16 - Hardened Containers and Distroless Deployments|Chapter 16]], [[Chapter 17 - Standalone Linux Binaries, Native GUI Distribution, and Production Operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _Compilation, Cargo Toolchain, and Workspaces_
