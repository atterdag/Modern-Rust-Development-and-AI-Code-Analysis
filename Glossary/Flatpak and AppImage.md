---
aliases:
  - "Flatpak"
  - "AppImage"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# Flatpak and AppImage

- **Definition**: Universal packaging formats for distributing desktop applications across all Linux distributions without dependency conflicts.
    - _AppImage_: A self-mounting ISO 9660 filesystem image containing the binary and its bundled dynamic libraries, executing directly without root installation.
    - _Flatpak_: A sandboxed desktop application framework using Linux kernel namespaces, cgroups, and OSTree repositories to enforce permission isolation (D-Bus, network, filesystem).
- **Architectural Context**: Standardizes binary distribution for native Rust GUI applications across Ubuntu, Fedora, Arch, and enterprise Linux workstations.
- **Curriculum Reference**: [[Chapter 17 - Standalone Linux Binaries, Native GUI Distribution, and Production Operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
