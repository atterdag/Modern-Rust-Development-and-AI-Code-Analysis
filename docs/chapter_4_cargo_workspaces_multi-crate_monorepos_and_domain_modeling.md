---
title: "Chapter 4: Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling"
aliases:
  - "Chapter 4"
description: "Scales the single binary into a multi-crate Cargo workspace with shared dependencies, lints and patching, and applies domain-driven design with the Newtype and Type-State patterns."
type: "chapter"
chapter: 4
part: 2
part_title: "Codebase Architecture, Multi-Crate Monorepos & Living Documentation"
primary_domain: "Monorepo Architecture"
reading_order: 6
previous: "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
next: "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
prerequisites:
  - "[[chapter_3_traits_generics_and_industrial_error_architecture|Chapter 3]]"
recommended_prerequisites:
  - "[[chapter_2_demystifying_the_borrow_checker|Chapter 2]]"
assumed_knowledge:
  - "Basic domain-driven design vocabulary is helpful"
learning_objectives:
  - "Structure a Cargo workspace with a root manifest, shared dependencies and lint configuration"
  - "Integrate external repositories with path dependencies and [patch] overrides"
  - "Eliminate primitive obsession with the Newtype pattern"
  - "Encode legal state transitions at compile time with the Type-State pattern"
  - "Enforce layer boundaries between crates"
key_concepts:
  - "[[Algebraic Data Types]]"
  - "[[Cargo Workspace]]"
  - "[[Marker Traits]]"
  - "[[Move Semantics]]"
  - "[[Newtype Pattern]]"
  - "[[Orphan Rule]]"
  - "[[Path Patching]]"
  - "[[Tagged Unions]]"
  - "[[Type-State Pattern]]"
  - "[[Workspace Inheritance]]"
technologies:
  - "cargo"
  - "Cargo workspaces"
deliverable: "The telemetry-suite Cargo workspace, partitioned into telemetry-core, telemetry-domain, telemetry-infra and telemetry-app."
artifacts:
  - "telemetry-suite"
  - "telemetry-core"
  - "telemetry-domain"
  - "telemetry-infra"
  - "telemetry-app"
milestone_gate: "Gate 2: Architecture Mastery (after Chapter 6)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
  - "Track C: Formal Verification & Enterprise Governance"
external_resources:
  - "Rust for Python Programmers (Microsoft)"
  - "Rust for Rustaceans (Jon Gjengset)"
  - "Effective Rust (David Drysdale)"
tags:
  - "chapter"
  - "part-2"
---

# Chapter 4: Cargo Workspaces, Multi-Crate Monorepos, and Domain Modeling

Systems software that outgrows the boundaries of a single binary faces structural friction. In dynamic scripting environments such as Python or Perl, scaling an application typically involves creating nested directory packages, dropping package indicator files into subdirectories, and relying on runtime path resolution to stitch components together. This dynamic modularity defers dependency conflicts, circular imports, and missing symbols to runtime execution. In contrast, Rust approaches modular systems engineering through deterministic, compile-time boundaries known as **Cargo Workspaces** and **Crates**.

By decomposing monolithic applications into discrete, cohesive crates within a unified workspace, engineering teams achieve parallel compilation, enforceable dependency boundaries, and strict encapsulation. Concurrently, Rust’s affine type system enables **Domain-Driven Design (DDD)** patterns—most notably **Newtypes** and **Type-State Machines**—that eliminate primitive obsession and make invalid operational states impossible to express in executable machine code.

This chapter evolves the `log-inspector` tool developed across earlier chapters into an enterprise-grade, distributed telemetry platform (`telemetry-platform`). It establishes the architectural principles of multi-crate monorepos, demonstrates how to integrate disparate external repositories through Cargo patching, and implements zero-cost domain models that shift business logic validation from brittle runtime assertions directly into the compiler’s type checker.

## 1. From Single Binary to Multi-Crate Workspace: The Architectural Scale-Up

In Chapters 1 and 2, the telemetry tool existed as a standalone package with a single manifest and an internal module hierarchy. While sufficient for a focused command-line utility, real-world systems require ingestion from diverse network protocols, complex domain filtering, persistent storage drivers, and decoupled user interfaces.

Attempting to house an entire distributed system inside a single crate leads to several operational bottlenecks:

- **Compilation Bottlenecks**: The Rust compiler operates at the crate level as its primary compilation unit. In a single massive crate, modifying a single internal helper function can trigger broad recompilation and code-generation passes across all modules, reducing the benefits of fine-grained incremental builds.
- **Architectural Degradation and Cyclical Dependencies**: Without hard compiler-enforced crate boundaries, private implementation details leak across domain concerns. Database drivers end up directly calling command-line presentation helpers, and business domain logic becomes tightly coupled to third-party wire formats.
- **Dependency Bloat**: A single crate shares one dependency manifest. A lightweight command-line client binary is forced to compile and link heavy database drivers, cryptography engines, and HTTP server frameworks simply because they reside in the same project manifest.

### The Workspace Model

A Cargo Workspace provides a mechanism to manage multiple related packages that share a single build directory, a unified lockfile (`Cargo.lock`), and a synchronized dependency resolution graph. Rather than compiling each service or library as an isolated silo with disparate dependency versions, the workspace forces all internal crates to resolve identical dependency versions across the entire project.

To support large-scale enterprise engineering, workspaces should follow a disciplined, unidirectional layered architecture:

```text
telemetry-platform/
├── Cargo.toml                      (Root workspace manifest)
├── Cargo.lock                      (Unified dependency lockfile)
├── crates/
│   ├── shared/
│   │   ├── identifiers/            (Pure Newtype IDs: TenantId, StreamId)
│   │   └── models/                 (Pure data schemas, zero internal dependencies)
│   ├── infra/
│   │   ├── config/                 (Environment and profile parsing)
│   │   └── logging/                (Structured tracing initialization)
│   ├── domain/
│   │   └── telemetry/              (Core domain logic and Type-State pipeline)
│   ├── app/
│   │   └── orchestrator/           (Workflow orchestration, pipeline tasks)
│   └── entry/
│       └── inspector-cli/          (User-facing binary entry point)
└── target/                         (Shared build output directory)
```

The layers enforce a strict downward dependency hierarchy:

1. **Entry Layer (**`**crates/entry/**`**)**: Contains executable binaries such as CLI utilities and service daemons. Binaries wire dependencies together, instantiate configurations, and invoke orchestrator workflows. Entry crates may depend on all lower layers.
2. **Application Layer (**`**crates/app/**`**)**: Manages business workflows, service coordination, and lifecycle management without owning low-level protocol formats or relational database schemas.
3. **Domain Layer (**`**crates/domain/**`**)**: Contains bounded domain contexts, business rules, and state transition engines. Domain crates depend only on infrastructure traits and pure shared models; they never depend on entry points, sibling domain crates, or user-interface concerns.
4. **Infrastructure Layer (**`**crates/infra/**`**)**: Houses cross-cutting technical concerns: logging sinks, database connection pools, telemetry exporters, and configuration loaders.
5. **Shared Layer (**`**crates/shared/**`**)**: Contains leaf crates defining pure data representations, primitive newtypes, and foundational traits. Shared crates have zero internal dependencies on any other workspace crates.

## 2. Mastering the Root Manifest: Workspace Dependencies, Lints, and Profile Governance

The root `Cargo.toml` in a workspace is not a package manifest; it does not declare package metadata or compile a binary directly. Instead, it defines workspace membership, centralizes third-party dependency versions, and establishes strict compiler lint baselines across all member crates.

### Centralized Dependency and Lint Specification

In unmanaged Rust projects, each subcrate declared its own dependency versions, resulting in version drift where one crate pulled an older version of a library and another pulled a newer release. Modern Cargo manifests resolve this via workspace dependency tables and workspace lint configurations.

Below is the production-grade root manifest for the `telemetry-platform` monorepo:

```toml
[workspace]
resolver = "2"
members = [
    "crates/shared/*",
    "crates/infra/*",
    "crates/domain/*",
    "crates/app/*",
    "crates/entry/*",
]

[workspace.package]
version = "0.2.0"
edition = "2024"
authors = ["Infrastructure Architecture Group"]
license = "MIT OR Apache-2.0"

[workspace.dependencies]
# Internal workspace crates (path-referenced)
telemetry-identifiers = { path = "crates/shared/identifiers" }
telemetry-models = { path = "crates/shared/models" }
telemetry-domain = { path = "crates/domain/telemetry" }
telemetry-config = { path = "crates/infra/config" }
telemetry-logging = { path = "crates/infra/logging" }

# External foundational ecosystem crates
serde = { version = "1.0.210", features = ["derive"] }
serde_json = "1.0.128"
thiserror = "2.0.11"
anyhow = "1.0.95"
tracing = "0.1.41"
tracing-subscriber = { version = "0.3.19", features = ["env-filter", "fmt", "json"] }
regex = "1.11.1"
uuid = { version = "1.11.0", features = ["v4", "serde"] }
chrono = { version = "0.4.39", default-features = false, features = ["clock", "serde"] }

[workspace.lints.rust]
unsafe_code = "deny"
missing_debug_implementations = "warn"
unreachable_pub = "warn"

[workspace.lints.clippy]
all = { level = "deny", priority = -1 }
pedantic = { level = "warn", priority = -1 }
unwrap_used = "deny"
expect_used = "deny"
panic = "deny"
todo = "deny"
unimplemented = "deny"
clone_on_ref_ptr = "deny"
module_name_repetitions = "allow"
```

### Inheriting Manifest Settings in Child Crates

Child crates import centralized metadata, dependencies, and lint sets by declaring `workspace = true`. Consider the manifest for the domain crate `crates/domain/telemetry/Cargo.toml`:

```toml
[package]
name = "telemetry-domain"
version.workspace = true
edition.workspace = true
authors.workspace = true
license.workspace = true

[lints]
workspace = true

[dependencies]
telemetry-identifiers = { workspace = true }
telemetry-models = { workspace = true }
serde = { workspace = true }
thiserror = { workspace = true }
tracing = { workspace = true }
uuid = { workspace = true }
chrono = { workspace = true }

[dev-dependencies]
serde_json = { workspace = true }
```

By leveraging `workspace = true`, child crates completely eliminate duplicate version declarations. If the engineering organization upgrades a shared dependency, modifying the single entry in the root manifest updates the dependency graph across all internal crates synchronously. Furthermore, the workspace lint directive guarantees that no individual crate can silently relax Clippy checks or re-introduce banned unwrap calls without an explicit, documented override.

### Workspace Build Engineering and Performance

As monorepos scale to tens of crates, managing compilation overhead becomes essential:

- **Unified Artifact Caching via** `**CARGO_TARGET_DIR**`: In environments where developers maintain multiple git worktrees or concurrent development branches, build artifacts can consume tens of gigabytes of disk space and force redundant recompilations. Configuring the `CARGO_TARGET_DIR` environment variable redirects all builds across projects to a unified, shared cache directory, maximizing intermediate artifact reuse.
- **Compilation Profiling via** `**cargo build --timings**`: Cargo provides built-in instrumentation to identify bottlenecks in the crate dependency graph. Executing `cargo build --timings` produces an interactive HTML report detailing unit compilation durations, codegen bottlenecks, and concurrency utilization. Crates that sit on the critical path of the dependency tree can be optimized or split to maximize multi-core CPU saturation.

## 3. Integrating Disparate Repositories: Dependencies, Patching, and Vendor Orchestration

In enterprise infrastructure environments, software systems do not live in total isolation. An enterprise telemetry platform frequently depends on internal shared libraries hosted across disparate source repositories, such as a centralized corporate identity library or a specialized compression algorithm.

Cargo provides robust mechanisms to consume, override, and vendor code from external repositories without disrupting local development workflows.

### Dependency Sourcing Strategies

When integrating crates from outside the immediate monorepo, Cargo supports three primary dependency sources:

1. **Registry Dependencies**: Crates fetched from public or private package registries.
2. **Git Dependencies**: Crates pulled directly from remote repositories, pinned to specific tags, branches, or commit hashes.
3. **Path Dependencies**: Crates sourced from relative local filesystem locations.

```toml
[dependencies]
# Pinned to an explicit immutable commit hash for supply-chain reproducibility
corporate-identity = { git = "https://example.com/platform/identity-rust.git", rev = "d4e28fa" }

# Pinned to an official semantic release tag
custom-compression = { git = "https://example.com/platform/compression-codec.git", tag = "v1.4.0" }
```

### The Patch Table: Seamless Local Overrides

A common friction point in multi-repository development occurs when a developer needs to make simultaneous changes to an application and an external library dependency. In scripting ecosystems, developers often resort to running mutable editable installations or editing runtime virtual environments, creating brittle local configurations.

Cargo solves this cleanly through the `[patch]` table in the root manifest. The patch section instructs the compiler to substitute a specified dependency source across all crates in the workspace:

```toml
# In root Cargo.toml

# Override a remote git dependency with a local checkout during active development
[patch."https://example.com/platform/identity-rust.git"]
corporate-identity = { path = "../external-identity-checkout" }

# Override a published registry dependency with an emergency local hotfix
[patch.crates-io]
regex = { path = "../vendor/regex-hotfixed" }
```

When Cargo processes the build, it swaps the remote dependency with the local directory without requiring developers to touch any child crate manifests. Once the external change is merged upstream, removing the patch block immediately re-attaches the workspace to the official remote source.

### Auditing and Governing the Dependency Tree

Because multi-crate workspaces can accumulate transitive dependencies rapidly, engineering teams must actively monitor dependency sprawl using toolchain inspection commands:

- `cargo tree`: Displays the complete dependency hierarchy.
- `cargo tree --duplicates`: Flags packages that appear multiple times in the dependency graph due to incompatible semantic version requirements across transitive crates. Resolving duplicates reduces binary size and prevents confusing compiler errors where identical types originating from different crate versions cannot be passed across function boundaries.
- `cargo audit`: Cross-references the resolved lockfile against the vulnerability advisory database, blocking builds that introduce known security defects.

## 4. Domain-Driven Design I: Eliminating Primitive Obsession with the Newtype Pattern

In dynamically typed languages, developers routinely succumb to **primitive obsession**—representing complex domain concepts using generic scalar primitives like integers and strings.

Consider a function signature exhibiting primitive obsession:

```rust
// Naive implementation exhibiting primitive obsession
fn route_telemetry(tenant_id: u64, stream_id: u64, trace_id: u64, payload: &str) {
    // ...
}
```

Because `tenant_id`, `stream_id`, and `trace_id` share the identical underlying scalar type (`u64`), the compiler cannot detect when a developer accidentally transposes arguments:

```rust
// Silent defect: stream_id and tenant_id are inverted at the call site!
route_telemetry(stream_id, tenant_id, trace_id, "payload");
```

This compiles cleanly, runs without error, and routes telemetry data into the wrong customer's partition, causing severe data isolation failures.

### Type Aliases versus True Newtypes

A common beginner mistake is attempting to solve this via type aliases (`type TenantId = u64;`). As shown below, type aliases offer zero protection against transposition:

|   |   |   |   |
|---|---|---|---|
|Pattern|Definition Syntax|Runtime Memory Layout|Type Safety Guarantee|
|**Type Alias**|`type TenantId = u64;`|8 bytes (scalar `u64`)|**None**. Completely interchangeable with `u64` or `StreamId`; compiler allows accidental swapping.|
|**Newtype**|`struct TenantId(u64);`|8 bytes (`repr(transparent)`)|**Absolute**. Discrete type in the type system; passing a `StreamId` triggers a fatal compile-time error.|

### Zero-Cost Newtypes

Rust solves primitive obsession through the **Newtype Pattern**—wrapping an underlying primitive in a single-field tuple struct. Because Rust compiles abstractions away via monomorphization, a tuple struct containing a single field possesses the exact same runtime memory layout and performance characteristics as the raw primitive, but introduces an unbridgeable barrier in the type system.

Let us construct our domain identifiers inside `crates/shared/identifiers/src/lib.rs`:

```rust
use serde::{Deserialize, Serialize};
use std::fmt;

/// Strongly typed identifier representing a discrete customer organization.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[repr(transparent)]
pub struct TenantId(u64);

impl TenantId {
    /// Associated constructor validating operational invariants.
    pub const fn from_raw(id: u64) -> Self {
        Self(id)
    }

    /// Exposes the underlying scalar representation immutably.
    pub const fn as_raw(self) -> u64 {
        self.0
    }
}

impl fmt::Display for TenantId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "tenant_{:08x}", self.0)
    }
}

/// Strongly typed identifier representing an isolated log ingestion stream.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[repr(transparent)]
pub struct StreamId(uuid::Uuid);

impl StreamId {
    pub fn new_v4() -> Self {
        Self(uuid::Uuid::new_v4())
    }

    pub fn from_uuid(id: uuid::Uuid) -> Self {
        Self(id)
    }

    pub fn as_uuid(&self) -> &uuid::Uuid {
        &self.0
    }
}

impl fmt::Display for StreamId {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "stream_{}", self.0)
    }
}
```

Refactoring the routing function immediately eradicates argument transposition:

```rust
pub fn route_telemetry(tenant_id: TenantId, stream_id: StreamId, payload: &str) {
    // ...
}

// Attempting to pass arguments out of order triggers a compile-time failure:
// route_telemetry(stream_id, tenant_id, "data");
// error[E0308]: mismatched types: expected `TenantId`, found `StreamId`
```

### Enforcing Invariants at Construction: Parse, Don't Validate

The power of the Newtype pattern multiplies when paired with encapsulation to enforce domain invariants. Rather than scattering defensive validation checks across every function that touches data, Rust code validates data once at the system boundary during construction.

Consider an `EventCategory` that must satisfy strict formatting constraints:

```rust
use thiserror::Error;

#[derive(Error, Debug, PartialEq, Eq)]
pub enum ModelError {
    #[error("Event category cannot be empty or exceed 32 characters (found {0} bytes)")]
    InvalidCategoryLength(usize),
    #[error("Event category contains forbidden characters: '{0}'")]
    InvalidCategoryCharacters(String),
}

/// Strongly typed domain wrapper guaranteeing an alphanumeric category tag.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct EventCategory(String);

impl EventCategory {
    /// Validates and parses a raw string into a guaranteed valid EventCategory.
    pub fn parse(candidate: impl Into<String>) -> Result<Self, ModelError> {
        let raw = candidate.into();
        let trimmed = raw.trim();

        if trimmed.is_empty() || trimmed.len() > 32 {
            return Err(ModelError::InvalidCategoryLength(trimmed.len()));
        }

        if !trimmed.chars().all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '_') {
            return Err(ModelError::InvalidCategoryCharacters(trimmed.to_string()));
        }

        Ok(Self(trimmed.to_string()))
    }

    /// Read-only access to the validated string slice.
    pub fn as_str(&self) -> &str {
        &self.0
    }
}
```

**Critical Encapsulation Principle: The** `**DerefMut**` **Anti-Pattern**

When implementing Newtypes, avoid implementing mutable dereferencing traits (`std::ops::DerefMut`) for the wrapped type. Implementing mutable dereferencing provides direct mutable access to the underlying field (`&mut String`), allowing external callers to append illegal characters or truncate the buffer, directly violating the invariants validated during construction. Expose immutable references through explicit accessor methods or read-only dereferencing only.

## 5. Domain-Driven Design II: The Type-State Pattern — Compile-Time State Machines

In enterprise architectures, data structures undergo multi-phase lifecycles. A raw telemetry event is ingested from a network socket, decoded from bytes, validated against tenant quotas, enriched with operational metadata, and finally persisted to storage or emitted to a streaming bus.

In scripting languages and naive systems code, this lifecycle is typically tracked using mutable state flags:

```python
# Naive dynamic pattern tracking state through boolean attributes
class TelemetryBatch:
    def __init__(self):
        self.is_parsed = False
        self.is_validated = False
        self.is_enriched = False
        self.data = []

    def emit_to_storage(self):
        if not self.is_validated:
            raise RuntimeError("Cannot emit unvalidated telemetry batch!")
        # Emit logic...
```

This design introduces widespread runtime vulnerability:

- The check happens at runtime; if a developer forgets the guard or misses a code branch, unvalidated data corrupts production streams.
- Every method must inspect and branch on state flags, introducing cognitive overhead and performance penalties.
- Methods remain callable regardless of whether the object is in a valid state to receive them.

### The Type-State Architecture

The **Type-State Pattern** encodes the lifecycle phase of a data structure directly into its static type parameter. By consuming the struct instance by value in transition methods, the previous state is destroyed, and the compiler statically prevents methods from being called out of order.

The mechanics rely on three zero-cost language features:

1. **Zero-Sized Types (ZSTs)**: Empty structs that occupy zero bytes of memory at runtime, serving purely as compile-time markers.
2. `**std::marker::PhantomData**`: A zero-cost marker informing the compiler that a generic type parameter is conceptually associated with the struct, even if not stored as physical fields.
3. **Affine Move Semantics**: Consuming values during state transition methods, permanently invalidating the previous state binding.

### Pipeline Lifecycle Transitions

The table below outlines the deterministic lifecycle transitions enforced by the pipeline:

|   |   |   |   |   |   |
|---|---|---|---|---|---|
|Initial State|Transition Method|Required Argument|Consumed By Value?|Resulting State|Permitted Operations|
|`Raw`|`parse(self)`|None|Yes|`Parsed`|Read line count, trigger validation|
|`Parsed`|`validate(self)`|`scope: &str`|Yes|`Validated`|Inspect validation metadata, trigger enrichment|
|`Validated`|`enrich(self)`|`cluster_env: &str`|Yes|`Enriched`|Execute final storage persistence|
|`Enriched`|`emit_to_storage(&self)`|None|No (Terminal)|`Enriched`|Persist to disk, stream to network|

Let us implement this pipeline in `crates/domain/telemetry/src/pipeline.rs`:

```rust
use std::marker::PhantomData;
use telemetry_identifiers::{StreamId, TenantId};
use telemetry_models::EventCategory;
use thiserror::Error;

#[derive(Error, Debug)]
pub enum PipelineError {
    #[error("Payload empty or corrupted")]
    CorruptedPayload,
    #[error("Tenant quota exceeded for stream: {0}")]
    QuotaExceeded(StreamId),
}

// -----------------------------------------------------------------------------
// 1. Compile-Time State Marker Types (Zero-Sized Types)
// -----------------------------------------------------------------------------

#[derive(Debug)]
pub struct Raw;

#[derive(Debug)]
pub struct Parsed {
    pub line_count: usize,
}

#[derive(Debug)]
pub struct Validated {
    pub line_count: usize,
    pub validation_scope: String,
}

#[derive(Debug)]
pub struct Enriched {
    pub line_count: usize,
    pub validation_scope: String,
    pub environment: String,
}

// -----------------------------------------------------------------------------
// 2. The Generic State Machine Container
// -----------------------------------------------------------------------------

#[derive(Debug)]
pub struct TelemetryPipeline<State> {
    tenant_id: TenantId,
    stream_id: StreamId,
    category: EventCategory,
    payload: Vec<u8>,
    state: State,
    _marker: PhantomData<State>,
}

// -----------------------------------------------------------------------------
// 3. State-Specific Implementations and Transitions
// -----------------------------------------------------------------------------

// Phase A: Inception (Only callable when in Raw state)
impl TelemetryPipeline<Raw> {
    pub fn new(tenant_id: TenantId, stream_id: StreamId, category: EventCategory, payload: Vec<u8>) -> Self {
        Self {
            tenant_id,
            stream_id,
            category,
            payload,
            state: Raw,
            _marker: PhantomData,
        }
    }

    /// Parses raw bytes into structured lines. Consumes self by value.
    pub fn parse(self) -> Result<TelemetryPipeline<Parsed>, PipelineError> {
        if self.payload.is_empty() {
            return Err(PipelineError::CorruptedPayload);
        }

        let lines = self.payload.iter().filter(|&&b| b == b'\n').count() + 1;

        tracing::debug!(
            tenant = %self.tenant_id,
            stream = %self.stream_id,
            lines = lines,
            "Successfully parsed raw telemetry buffer"
        );

        Ok(TelemetryPipeline {
            tenant_id: self.tenant_id,
            stream_id: self.stream_id,
            category: self.category,
            payload: self.payload,
            state: Parsed { line_count: lines },
            _marker: PhantomData,
        })
    }
}

// Phase B: Validation (Only callable when in Parsed state)
impl TelemetryPipeline<Parsed> {
    pub fn line_count(&self) -> usize {
        self.state.line_count
    }

    /// Validates tenant authorization and ingestion quota. Consumes self by value.
    pub fn validate(self, scope: &str) -> Result<TelemetryPipeline<Validated>, PipelineError> {
        if self.state.line_count > 10_000 {
            return Err(PipelineError::QuotaExceeded(self.stream_id));
        }

        Ok(TelemetryPipeline {
            tenant_id: self.tenant_id,
            stream_id: self.stream_id,
            category: self.category,
            payload: self.payload,
            state: Validated {
                line_count: self.state.line_count,
                validation_scope: scope.to_string(),
            },
            _marker: PhantomData,
        })
    }
}

// Phase C: Enrichment (Only callable when in Validated state)
impl TelemetryPipeline<Validated> {
    /// Enriches telemetry with infrastructure metadata. Consumes self by value.
    pub fn enrich(self, cluster_environment: &str) -> TelemetryPipeline<Enriched> {
        TelemetryPipeline {
            tenant_id: self.tenant_id,
            stream_id: self.stream_id,
            category: self.category,
            payload: self.payload,
            state: Enriched {
                line_count: self.state.line_count,
                validation_scope: self.state.validation_scope,
                environment: cluster_environment.to_string(),
            },
            _marker: PhantomData,
        }
    }
}

// Phase D: Final Emission (Terminal state: Only callable when in Enriched state)
impl TelemetryPipeline<Enriched> {
    /// Emits the validated, enriched telemetry payload to the event bus.
    pub fn emit_to_storage(&self) -> Result<(), PipelineError> {
        tracing::info!(
            tenant = %self.tenant_id,
            stream = %self.stream_id,
            category = self.category.as_str(),
            env = %self.state.environment,
            records = self.state.line_count,
            "Committing enriched telemetry payload to distributed storage"
        );
        Ok(())
    }
}
```

### Compile-Time Verification in Action

To understand why this architecture enhances infrastructure reliability, observe how the compiler responds to incorrect API consumption:

```rust
use telemetry_domain::pipeline::TelemetryPipeline;
use telemetry_identifiers::{StreamId, TenantId};
use telemetry_models::EventCategory;

fn execute_pipeline() -> Result<(), Box<dyn std::error::Error>> {
    let tenant = TenantId::from_raw(42);
    let stream = StreamId::new_v4();
    let category = EventCategory::parse("metrics.network")?;
    let raw_bytes = b"status=200 latency=12ms\nstatus=500 latency=84ms".to_vec();

    // 1. Instantiate in Raw state
    let raw_pipeline = TelemetryPipeline::new(tenant, stream, category, raw_bytes);

    // 2. Transition Raw -> Parsed
    let parsed_pipeline = raw_pipeline.parse()?;

    // -------------------------------------------------------------------------
    // CRITICAL TEST: Attempt to emit directly from the Parsed state!
    // -------------------------------------------------------------------------
    // parsed_pipeline.emit_to_storage();
    //
    // COMPILER ERROR:
    // no method named `emit_to_storage` found for struct `TelemetryPipeline<Parsed>`
    // in the current scope.
    // Reason: `emit_to_storage` is ONLY implemented for `TelemetryPipeline<Enriched>`.

    // 3. Transition Parsed -> Validated
    let validated_pipeline = parsed_pipeline.validate("default-audit-scope")?;

    // 4. Transition Validated -> Enriched
    let enriched_pipeline = validated_pipeline.enrich("production-eu-west-1");

    // 5. Valid call on terminal state
    enriched_pipeline.emit_to_storage()?;

    Ok(())
}
```

By expressing the state machine via generic type parameters and consuming instances by value, developers cannot omit validation, cannot reuse stale buffers, and cannot trigger invalid operational states. The entire class of runtime state bugs ceases to exist.

## 6. Architectural Verification and Layer Integrity Enforcement

Building a multi-crate workspace provides strong separation of concerns, but as teams expand and velocity increases, developers may inadvertently introduce cross-domain couplings or upward dependencies.

To maintain clean architectural boundaries over time, projects should establish automated verification gates in their Continuous Integration pipelines.

### Architectural Rules Matrix

|   |   |   |
|---|---|---|
|Layer|Permitted Downward Dependencies|Strictly Forbidden Dependencies|
|`**crates/entry/**`|`crates/app`, `crates/domain`, `crates/infra`, `crates/shared`|None (Top-level orchestrator)|
|`**crates/app/**`|`crates/domain`, `crates/infra`, `crates/shared`|`crates/entry`|
|`**crates/domain/**`|`crates/infra` (traits only), `crates/shared`|`crates/entry`, `crates/app`, sibling domain crates|
|`**crates/infra/**`|`crates/shared`|`crates/domain`, `crates/app`, `crates/entry`|
|`**crates/shared/**`|Standard library and third-party foundational crates|All internal workspace crates|

### Constructor Dependency Injection Across Crate Boundaries

To uphold layer isolation, services and repositories should receive their dependencies explicitly through constructor parameters rather than looking up global application state. In idiomatic Rust architectures:

- **Repository Constructors (Reference Pattern)**: Repositories borrow connection handles or pools (`pub fn new(db: &DbPool) -> Self`) to signal lightweight data access encapsulation.
- **Service Constructors (Owned Pattern)**: Application and orchestration services take ownership of their dependencies (`pub fn new(repo: TelemetryRepository, config: ServiceConfig) -> Self`), ensuring the service explicitly controls the lifecycle of its operational collaborators.

### Automated Boundary Auditing in CI

Teams can enforce these rules deterministically using workspace verification commands in automated CI workflows:

```text
1. cargo check --workspace --all-targets
   Validates type resolution and borrowing rules across all workspace crates simultaneously.

2. cargo clippy --workspace --all-targets -- -D warnings
   Enforces workspace-wide lint rules, preventing unwrap usage and unhandled states.

3. cargo test --workspace
   Runs unit and integration tests across all layered crates within a single unified target cache.

4. cargo tree --duplicates
   Scans the unified Cargo.lock to flag duplicate dependency versions before they cause binary bloat.
```

## Summary & Next Steps

This chapter transformed the single-binary utility of earlier chapters into an enterprise-scale, layered Cargo workspace. By combining multi-crate dependency governance, zero-cost Newtypes, and the Type-State compile-time state machine, the architecture guarantees memory safety, modular build reuse, and domain correctness.

In **Chapter 5: Concurrency Foundations & Asynchronous Runtime Mechanics**, we will activate the concurrent execution engine of this modular workspace—exploring `Send` and `Sync` invariants, thread synchronization via message-passing channels, and asynchronous I/O scheduling powered by the **Tokio** runtime.