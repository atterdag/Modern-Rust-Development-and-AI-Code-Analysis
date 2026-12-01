---
aliases:
  - "Borrowing & References (&T and &mut T)"
  - "borrowing"
  - "shared reference"
  - "mutable reference"
  - "&T"
  - "&mut T"
description: "A language mechanism allowing code to inspect or mutate data without taking ownership. &T denotes a shared, immutable reference; &mut T denotes an exclusive, mutable reference."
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
  - "[[Affine Type System]]"
  - "[[Move Semantics]]"
related:
  - "[[Aliasing XOR Mutability]]"
  - "[[Lifetimes]]"
  - "[[Slices]]"
tags:
  - "glossary"
---

# Borrowing & References (`&T` and `&mut T`)

- **Definition**: A language mechanism allowing code to inspect or mutate data without taking ownership. `&T` denotes a shared, immutable reference; `&mut T` denotes an exclusive, mutable reference.
- **Mechanical Reality**: Under the hood, references compile directly to non-null machine pointers. The compiler statically enforces pointer validity without checking null flags at runtime.
- **Architectural Context**: Foundation of zero-copy read pipelines and deterministic in-place mutation across software boundaries.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
