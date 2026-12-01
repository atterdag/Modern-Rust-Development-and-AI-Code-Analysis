---
aliases:
  - "Wayland Compositor vs X11 Display Server"
  - "Wayland"
  - "X11"
  - "Wayland compositor"
description: "The core display architectures powering graphical desktop environments on Linux."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 5
part_title: "Web Frontends & Native Linux Desktop Applications"
introduced_in: "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
chapters:
  - "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
  - "[[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]]"
prerequisites: []
related:
  - "[[Hardware Acceleration vs Software Fallback]]"
  - "[[Retained-Mode vs Immediate-Mode GUI]]"
tags:
  - "glossary"
---

# Wayland Compositor vs X11 Display Server

- **Definition**: The core display architectures powering graphical desktop environments on Linux.
    - _X11_: Legacy client-server windowing protocol relying on a central X server to manage window positions, drawing, and input event routing.
    - _Wayland_: Modern display protocol where the window compositor _is_ the display server. Clients render directly into private pixel buffers (using EGL/Vulkan) and share buffer file descriptors with the compositor, eliminating tearing and latency.
- **Architectural Context**: Native Rust desktop applications must support Wayland natively while providing fallback compatibility for X11 environments.
- **Curriculum Reference**: [[chapter_15_native_linux_desktop_gui_applications|Chapter 15]], [[chapter_17_standalone_linux_binaries_native_gui_distribution_and_production_operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
