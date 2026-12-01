---
aliases: []
description: "A marker trait signaling that a type's values can be duplicated through an implicit bitwise stack copy (memcpy) without invalidating the source binding."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
prerequisites:
  - "[[Move Semantics]]"
  - "[[Marker Traits]]"
related:
  - "[[Clone Trait]]"
tags:
  - "glossary"
---

# Copy Trait

- **Definition**: A marker trait signaling that a type's values can be duplicated through an implicit bitwise stack copy (`memcpy`) without invalidating the source binding.
- **Mechanical Reality**: Restricted to types where every constituent member resides entirely on the stack and implements `Copy` (e.g., primitive integers, floats, booleans, fixed-size arrays of `Copy` types, raw pointers). Types implementing `Drop` cannot implement `Copy` because an implicit shallow duplicate would result in a double-free when dropped.
- **Architectural Context**: Enables ergonomic, pass-by-value semantics for scalar identifiers, status codes, and timestamps without heap allocation or move overhead.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
