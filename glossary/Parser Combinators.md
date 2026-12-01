---
aliases:
  - "Parser Combinators (nom and chumsky)"
  - "parser combinator"
  - "nom"
  - "chumsky"
description: "A functional programming technique where small, dedicated parsing functions (recognizing integers, whitespace, identifiers) are composed using higher-order combinators (alt, tuple, many0) to parse complex formal grammars."
type: "glossary-term"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
part: 4
part_title: "Business Rule Engines & Formal Verification (DMN & FEEL)"
introduced_in: "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
chapters:
  - "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[Slices]]"
  - "[[Option and Result]]"
related:
  - "[[Abstract Syntax Tree]]"
  - "[[Zero-Copy Architecture]]"
  - "[[FEEL]]"
tags:
  - "glossary"
---

# Parser Combinators (`nom` and `chumsky`)

- **Definition**: A functional programming technique where small, dedicated parsing functions (recognizing integers, whitespace, identifiers) are composed using higher-order combinators (`alt`, `tuple`, `many0`) to parse complex formal grammars.
- **Mechanical Reality**: Operates on zero-copy input slices (`&str` or `&[u8]`). If a branch matches, it advances the slice pointer and returns the parsed AST node without heap reallocation.
- **Architectural Context**: Powers the lexical analysis and parsing phases of the `feel-engine` evaluator.
- **Curriculum Reference**: [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
