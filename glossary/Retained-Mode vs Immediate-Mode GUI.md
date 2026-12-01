---
aliases:
  - "immediate mode"
  - "immediate-mode"
  - "retained mode"
  - "retained-mode"
description: "The two primary structural models for user interface rendering engines."
type: "glossary-term"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
part: 5
part_title: "Web Frontends & Native Linux Desktop Applications"
introduced_in: "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
chapters:
  - "[[chapter_15_native_linux_desktop_gui_applications|Chapter 15]]"
prerequisites: []
related:
  - "[[Fine-Grained Reactivity]]"
  - "[[Wayland vs X11]]"
tags:
  - "glossary"
---

# Retained-Mode vs Immediate-Mode GUI

- **Definition**: The two primary structural models for user interface rendering engines.
    - _Immediate-Mode (e.g., egui)_: The UI layout is discarded and redrawn entirely from scratch every single frame. Simple state model, but higher baseline GPU/CPU usage.
    - _Retained-Mode (e.g., Slint, Iced)_: The layout engine constructs an in-memory scene graph. Elements are redrawn only when underlying state changes or damage regions are flagged.
- **Architectural Context**: Retained-mode engines (Slint) are preferred for low-power Linux workstations and embedded telemetry monitors.
- **Curriculum Reference**: [[chapter_15_native_linux_desktop_gui_applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
