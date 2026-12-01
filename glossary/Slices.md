---
aliases:
  - "Slices (&[T] and &str)"
  - "slice"
  - "string slice"
  - "&str"
  - "&[T]"
description: "Dynamically sized, non-owning views into a contiguous sequence of elements stored in memory. &str represents a borrowed view into valid UTF-8 text; &[T] represents a borrowed view into an array or vector buffer."
type: "glossary-term"
domain: "Memory Representation, Ownership, and Lifetimes"
part: 0
part_title: "Foundational Overview and Systems Transition"
introduced_in: "[[chapter_0_paradigm_shift|Chapter 0]]"
chapters:
  - "[[chapter_0_paradigm_shift|Chapter 0]]"
  - "[[chapter_1_getting_started_with_rust_development|Chapter 1]]"
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Borrowing and References]]"
related:
  - "[[Dynamically Sized Types and Fat Pointers]]"
  - "[[Zero-Copy Architecture]]"
  - "[[Lifetimes]]"
tags:
  - "glossary"
---

# Slices (`&[T]` and `&str`)

- **Definition**: Dynamically sized, non-owning views into a contiguous sequence of elements stored in memory. `&str` represents a borrowed view into valid UTF-8 text; `&[T]` represents a borrowed view into an array or vector buffer.
- **Mechanical Reality**: Slices are fat pointers consisting of two 64-bit words: an 8-byte pointer to the starting memory address and an 8-byte length representing the count of elements/bytes.
- **Architectural Context**: Slices allow parsers, stream processors, and network routers to partition and inspect memory buffers without triggering heap copies.
- **Curriculum Reference**: [[chapter_0_paradigm_shift|Chapter 0]], [[chapter_1_getting_started_with_rust_development|Chapter 1]], [[chapter_2_demystifying_the_borrow_checker|Chapter 2]], [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Memory Representation, Ownership, and Lifetimes_
