---
aliases:
  - "immediate mode"
  - "immediate-mode"
  - "retained mode"
  - "retained-mode"
domain: "User Interfaces, Native Desktop, WebAssembly, and Production Deployment"
tags:
  - glossary
---

# Retained-Mode vs Immediate-Mode GUI

- **Definition**: The two primary structural models for user interface rendering engines.
    - _Immediate-Mode (e.g., egui)_: The UI layout is discarded and redrawn entirely from scratch every single frame. Simple state model, but higher baseline GPU/CPU usage.
    - _Retained-Mode (e.g., Slint, Iced)_: The layout engine constructs an in-memory scene graph. Elements are redrawn only when underlying state changes or damage regions are flagged.
- **Architectural Context**: Retained-mode engines (Slint) are preferred for low-power Linux workstations and embedded telemetry monitors.
- **Curriculum Reference**: [[Chapter 15 - Native Linux Desktop GUI Applications|Chapter 15]].

Part of [[Master Systems Architecture Glossary]] → _User Interfaces, Native Desktop, WebAssembly, and Production Deployment_
