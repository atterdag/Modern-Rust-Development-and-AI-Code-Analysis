---
aliases:
  - "Wayland Compositor vs X11 Display Server"
  - "Wayland"
  - "X11"
  - "Wayland compositor"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# Wayland Compositor vs X11 Display Server

- **Definition**: The core display architectures powering graphical desktop environments on Linux.
    - _X11_: Legacy client-server windowing protocol relying on a central X server to manage window positions, drawing, and input event routing.
    - _Wayland_: Modern display protocol where the window compositor _is_ the display server. Clients render directly into private pixel buffers (using EGL/Vulkan) and share buffer file descriptors with the compositor, eliminating tearing and latency.
- **Architectural Context**: Native Rust desktop applications must support Wayland natively while providing fallback compatibility for X11 environments.
- **Curriculum Reference**: [[Chapter 15 - Native Linux Desktop GUI Applications|Chapter 15]], [[Chapter 17 - Standalone Linux Binaries, Native GUI Distribution, and Production Operations|Chapter 17]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
