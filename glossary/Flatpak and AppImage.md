---
aliases:
  - "Flatpak"
  - "AppImage"
description: "Universal packaging formats for distributing desktop applications across all Linux distributions without dependency conflicts."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 6
part_title: "Hardened Packaging, Containerization & Production Operations"
introduced_in: "[[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]]"
chapters:
  - "[[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]]"
prerequisites:
  - "[[Target Triples and Static Compilation]]"
related:
  - "[[Hardware Acceleration vs Software Fallback]]"
  - "[[Wayland vs X11]]"
tags:
  - "glossary"
---

# Flatpak and AppImage

- **Definition**: Universal packaging formats for distributing desktop applications across all Linux distributions without dependency conflicts.
    - _AppImage_: A self-mounting ISO 9660 filesystem image containing the binary and its bundled dynamic libraries, executing directly without root installation.
    - _Flatpak_: A sandboxed desktop application framework using Linux kernel namespaces, cgroups, and OSTree repositories to enforce permission isolation (D-Bus, network, filesystem).
- **Architectural Context**: Standardizes binary distribution for native Rust GUI applications across Ubuntu, Fedora, Arch, and enterprise Linux workstations.
- **Curriculum Reference**: [[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
