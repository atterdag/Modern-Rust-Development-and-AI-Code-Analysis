---
aliases:
  - "Parser Combinators (nom and chumsky)"
  - "parser combinator"
  - "nom"
  - "chumsky"
domain: "Formal Decision Modeling and Grammar Parsing (DMN & FEEL)"
tags:
  - glossary
---

# Parser Combinators (`nom` and `chumsky`)

- **Definition**: A functional programming technique where small, dedicated parsing functions (recognizing integers, whitespace, identifiers) are composed using higher-order combinators (`alt`, `tuple`, `many0`) to parse complex formal grammars.
- **Mechanical Reality**: Operates on zero-copy input slices (`&str` or `&[u8]`). If a branch matches, it advances the slice pointer and returns the parsed AST node without heap reallocation.
- **Architectural Context**: Powers the lexical analysis and parsing phases of the `feel-engine` evaluator.
- **Curriculum Reference**: [[Chapter 11 - Parsing and Interpreting the FEEL Protocol|Chapter 11]].

Part of [[Master Systems Architecture Glossary]] → _Formal Decision Modeling and Grammar Parsing (DMN & FEEL)_
