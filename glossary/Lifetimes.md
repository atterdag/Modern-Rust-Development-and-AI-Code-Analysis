---
aliases:
  - "Lifetimes and Lifetime Annotations ('a)"
  - "lifetime"
  - "lifetime annotation"
  - "lifetime annotations"
description: "Static parameters declared on structs and functions that name the scope for which referenced data must remain valid. Annotations do not alter how long values live; they inform the compiler's borrow checker of the relational dependencies between inputs and outputs."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 1
part_title: "Core Language & Systems Memory Architecture"
introduced_in: "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
chapters:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Borrowing and References]]"
related:
  - "[[Lifetime Elision]]"
  - "[[Slices]]"
  - "[[Zero-Copy Architecture]]"
tags:
  - "glossary"
---

# Lifetimes and Lifetime Annotations (`'a`)

- **Definition**: Static parameters declared on structs and functions that name the scope for which referenced data must remain valid. Annotations do not alter how long values live; they inform the compiler's borrow checker of the relational dependencies between inputs and outputs.
- **Mechanical Reality**: The borrow checker constructs an inference graph of lifetime regions. If an output reference outlives the input data it borrows, the compiler rejects compilation with error `E0597` ("does not live long enough").
- **Architectural Context**: Enables zero-copy structs (e.g., `LogEntry<'a>`) to hold borrowed string slices (`&'a str`) that point directly to memory-mapped file chunks or ingestion socket buffers without heap allocation.
- **Curriculum Reference**: [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
