---
title: Rust to rule them all!
description: A satirical tour of why Rust leaves other languages running for the verge, why AI agents ride along, and the route the curriculum takes from a small command-line tool to production.
type: overview
audience:
  - Software engineers moving from Perl, Python or other dynamic languages to Rust
start_here: "[[OVERVIEW|Rust Learning Path Primer]]"
tags:
  - overview
---

# Rust to rule them all!

![Rust to rule them all](assets/images/rust-to-rule-them-all.jpeg "Rust to rule them all!")

The picture is not subtle. A Rust war rig comes down the motorway with AI agents riding alongside on motorbikes, and the other programming languages run for the verge. It is unfair, of course. It is also not entirely wrong, and this curriculum is my attempt to explain why.

## Who is running, and why

**Python** runs first, in a hoodie, because Python has always been first. It is the friendliest language ever made. It will let you pass a string where a list of dictionaries was expected, and tell you about it on Tuesday, in production. By default it also runs your threads one at a time, because the Global Interpreter Lock lets only one of them hold the steering wheel.

**JavaScript** has already fallen over. Nobody pushed it. It tripped over `[] + {}`, which it evaluates to `"[object Object]"`, and it is still lying on the asphalt wondering why `typeof null` is `"object"`.

**Java** runs at a measured pace with a coffee in one hand. There is no reason to hurry, since the garbage collector will stop everything for a moment anyway. Java has a factory for its escape, and a factory for the factory.

**Go** looks surprised. Go was designed so that nobody could write anything too clever, and it has mostly succeeded. Its errors arrive as `if err != nil`, three lines at a time, like a ferry company announcing delays. It still has `nil`, and `nil` still panics.

**PHP** is smiling. PHP has survived every extinction event so far, and sees no reason this one should be different.

Then there are the two in armour, labelled **Legacy** and **Complex**. That is C and C++, and they are the only ones in the picture who could stop the war rig, because they are just as fast. The armour slows them down: forty years of undefined behaviour, use-after-free, and a manual that says "be careful". Microsoft and Google have both reported that about 70 percent of their serious security bugs are memory-safety bugs. Being careful, it turns out, does not scale.

## What the warlord brings

Rust is not the friendly one. The compiler works like the border check on the Øresund Bridge: every value must show who owns it, nothing crosses twice, and arguing does not make the queue move faster.

- One owner per value. Hand a value to someone else and it is gone from you. Use it again and the compiler stops you with `E0382` before the program exists.
- Many readers or one writer, never both. This single rule removes data races, iterator invalidation, and a surprising share of the bugs you find at three in the morning.
- No null. A value that might be missing is an `Option`, and the compiler will not let you forget to look inside.
- Errors are values. A function that can fail returns a `Result`. There is no exception travelling silently up the stack to surprise someone in another module.
- No garbage collector. Memory is returned the moment its owner goes out of scope, so nothing stops the world to tidy up.

The price is the queue. The first weeks with the borrow checker feel like being sent back to the end of the line for a missing stamp. Then the stamps become habit, and the programs that get through are the ones that work.

## Why the AI agents ride with Rust

The motorbikes in the picture are AI agents. They write code quickly and with confidence, and some of it is wrong. In Python, wrong code runs, and you find out later. In Rust, wrong code meets the border check: a compiler error with a code, a line number and usually a suggestion. The agent reads it, tries again, and converges. The compiler turns a guessing machine into one that has to be right before it is allowed to cross.

Rust's old cost was typing: exhaustive enums, newtypes, error types, trait implementations. Agents type for free. So the cost has moved from the human to the machine, and the guarantees have stayed with the compiler. That is a better deal than most languages were ever offered.

## The route

The curriculum follows one project, from a small log-reading command-line tool to a distributed telemetry platform with rule engines, a web frontend, a Linux desktop console and hardened containers. It takes eighteen chapters in six parts:

1. Core language: the toolchain, the borrow checker, traits and error handling. Starts at [[chapter_1_getting_started_with_rust_development|Chapter 1]].
2. Codebase architecture: workspaces, concurrency and documentation generated from code. Starts at [[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]].
3. Backend services: Axum, PostgreSQL, MongoDB and Kafka. Starts at [[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]].
4. Rule engines: a FEEL interpreter, DMN decision tables and automated architecture checks. Starts at [[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]].
5. User interfaces: WebAssembly in the browser and a native Linux desktop. Starts at [[chapter_14_modern_web_frontends_with_rust_and_webassembly|Chapter 14]].
6. Production: distroless containers, desktop packaging and observability. Starts at [[chapter_16_hardened_containers_and_distroless_deployments|Chapter 16]].

If you come from Perl or Python, [[chapter_0_paradigm_shift|Chapter 0]] translates what you already know. The [[foreword|Foreword]] makes the serious case for Rust in the age of AI-generated code, the [[OVERVIEW|Rust Learning Path Primer]] has the full map and reading tracks, and the [[Master Systems Architecture Glossary]] explains every term along the way.

The queue at the border is real. In my experience it is still shorter than the queue at the incident review.
