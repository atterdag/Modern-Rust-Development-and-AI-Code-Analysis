---
title: "Chapter 8: Relational Persistence with PostgreSQL and SQLx"
subtitle: "Compile-Time Verification and Zero-ORM Data Architecture"
aliases:
  - "Chapter 8"
description: "Implements the relational persistence adapter with SQLx and PostgreSQL: compile-time checked queries, offline query metadata, connection pooling, RAII transactions, migrations and container-based integration tests."
type: "chapter"
chapter: 8
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
primary_domain: "Relational Databases"
reading_order: 10
previous: "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
next: "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
prerequisites:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
recommended_prerequisites:
  - "[[chapter_4_cargo_workspaces_multi-crate_monorepos_and_domain_modeling|Chapter 4]]"
assumed_knowledge:
  - "SQL and relational schema design"
  - "Basic PostgreSQL usage"
learning_objectives:
  - "Verify queries against the schema at compile time with sqlx::query!"
  - "Use offline query metadata for reproducible CI builds"
  - "Tune asynchronous connection pools"
  - "Rely on RAII rollback for transactional consistency"
  - "Run embedded migrations and test against ephemeral PostgreSQL containers"
key_concepts:
  - "[[Compile-Time SQL Verification]]"
  - "[[Context Enrichment]]"
  - "[[Hexagonal Architecture]]"
  - "[[Newtype Pattern]]"
  - "[[RAII and Drop]]"
  - "[[SQLx Offline Mode]]"
  - "[[Traits]]"
  - "[[Type-State Pattern]]"
technologies:
  - "sqlx"
  - "PostgreSQL"
  - "testcontainers-rs"
deliverable: "The PostgresTelemetryRepository implementing the domain repository port, tested against ephemeral PostgreSQL containers."
artifacts:
  - "PostgresTelemetryRepository"
milestone_gate: "Gate 3: Data & Services Mastery (after Chapter 10)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
external_resources:
  - "Zero to Production in Rust (Luca Palmieri)"
tags:
  - "chapter"
  - "part-3"
---

# Chapter 8: Relational Persistence with PostgreSQL and SQLx — Compile-Time Verification and Zero-ORM Data Architecture

Relational database persistence in enterprise microservices represents a critical architectural crossroad. Dynamic environments typically delegate persistence to Object-Relational Mappers (ORMs) such as Python’s SQLAlchemy, Django ORM, or Perl’s DBIx::Class. While ORMs accelerate early prototyping by synthesizing SQL queries through dynamic object wrappers and reflection, they introduce systemic liabilities in high-throughput systems: runtime impedance mismatch, unpredictable N+1 query cascades, opaque query generation, and schema drift that only surfaces under production load.

In Rust systems engineering, persistence shifts to a zero-cost, type-safe paradigm. The `sqlx` framework provides an asynchronous, pure-Rust SQL client engineered for high-concurrency Tokio runtimes. Rather than abstracting relational semantics behind object hierarchies, SQLx preserves the expressive power of raw SQL while binding query results directly to Rust structs. Crucially, SQLx introduces compile-time query verification: during compilation, queries are checked against an active PostgreSQL database engine or an offline query cache. Syntactic typos, type mismatches, and incorrect nullability assumptions are caught by `rustc` before a single binary is packaged.

This chapter implements the relational persistence layer for our enterprise telemetry microservice. Building directly on the Clean/Hexagonal architecture established in Chapter 7, we implement the driven `TelemetryRepository` interface using `sqlx` and PostgreSQL, ensuring zero-cost deserialization, strict transaction safety, and resilient database connection pooling.

## 1. The Paradigm Shift: Compile-Time SQL vs. Dynamic ORMs

Dynamic scripting languages and traditional enterprise frameworks rely on heavy ORM layers to bridge the gap between relational tables and object graphs. In systems programming, this abstraction incurs severe computational and architectural penalties.

### The Liabilities of Dynamic ORMs

The traditional ORM abstraction introduces several architectural hazards in production:

1. **Hidden Query Inefficiencies**: Dynamic ORMs generate SQL dynamically at runtime. Lazy loading patterns frequently cause N+1 query cascades, where accessing a relational attribute inside an iteration loop triggers hundreds of individual database roundtrips.
2. **Runtime Schema Incoherence**: In dynamic environments, if a database migration renames a column from `severity` to `log_level` or alters a column from `NOT NULL` to `NULL`, the application compiler cannot detect the break. The mismatch only surfaces at runtime when a worker execution path evaluates the broken query.
3. **Memory and Allocation Bloat**: ORMs construct intermediate object trees, tracking changes, metadata flags, and dirty states for every retrieved row. This garbage collector pressure and heap churn degrades throughput and introduces non-deterministic latency spikes.
4. **Relational Impedance Mismatch**: Relational algebra operates on sets, projections, and joins, whereas object-oriented models operate on nested reference trees. Attempting to force relational operations into object inheritance models restricts developers from utilizing vendor-specific database optimizations such as PostgreSQL window functions, Common Table Expressions (CTEs), and JSONB operators.

### The SQLx Philosophy: Type Safety Without Object Abstraction

SQLx abandons the object-relational mapping layer in favor of compile-time verified relational queries.

|   |   |   |   |
|---|---|---|---|
|Dimension|Dynamic ORMs (SQLAlchemy, Django, DBIx)|Rust Traditional ORMs (Diesel)|SQLx Relational Persistence|
|**Query Syntax**|Dynamic Python/Perl method chains|Rust-specific DSL macro syntax|Standard raw PostgreSQL SQL|
|**Verification Phase**|Runtime execution|Compile-time via schema generation|Compile-time via PostgreSQL engine reflection|
|**Async Architecture**|Thread-blocking or wrapped async adapters|Historically synchronous thread pools|Native Tokio non-blocking async sockets|
|**Schema Driver**|Code-first model definitions|Database or CLI schema files|Native PostgreSQL SQL migration scripts|
|**Memory Cost**|High (object graphs, proxy wrappers)|Low (direct struct hydration)|Zero-cost (streamed byte deserialization)|

Under the SQLx model, developers write standard PostgreSQL queries. During `cargo build`, the procedural macro `sqlx::query!` intercepts the query string, dispatches it to a local or containerized PostgreSQL instance via the PostgreSQL Frontend/Backend protocol, and executes a `PREPARE` statement. The database query planner returns the exact input parameter types and output column nullability descriptors. SQLx generates typed Rust code at compile time that extracts the database wire bytes directly into stack or heap fields.

## 2. Asynchronous Connection Pooling and Runtime Mechanics

Relational database connections are computationally expensive operating system resources. Establishing a PostgreSQL TCP connection requires TCP handshakes, TLS negotiation, authentication exchanges, backend process forking on the PostgreSQL server, and memory allocation for query workspaces. High-throughput microservices must manage these connections through an asynchronous connection pool.

### The Lifecycle and State Machine of `PgPool`

In SQLx, `PgPool` is an asynchronous, thread-safe connection pool manager designed for non-blocking Tokio runtimes. Internally, `PgPool` wraps an `Arc` containing a queue of open PostgreSQL connections, semaphore permits, and health monitors. Cloning a `PgPool` is a cheap, zero-cost operation that copies only the reference-counted pointer.

The connection acquisition cycle flows across four distinct stages:

1. **Permit Request**: An Axum handler or Tokio background task calls `pool.acquire().await`. The calling task asynchronously requests a permit from the pool's internal Tokio semaphore.
2. **Idle Re-Use or Async Spawn**: If an idle connection exists and passes its health check, it is immediately checked out. If the pool has not reached its configured `max_connections` limit, a new asynchronous TCP/TLS connection to PostgreSQL is spawned without blocking other worker threads.
3. **Resource Yielding**: If all connections are active and the pool is saturated at `max_connections`, the calling Tokio task yields execution back to the runtime scheduler until a prior task completes.
4. **RAII Return**: When the acquired `PoolConnection` goes out of scope, its `Drop` implementation returns the connection to the idle pool queue without closing the physical TCP socket.

|   |   |   |
|---|---|---|
|Connection Pool Parameter|Recommended Default|Operational Purpose|
|`max_connections`|20–30 per instance|Caps concurrent open sockets to prevent exhausting database server processes.|
|`min_connections`|5|Maintains pre-warmed connections to eliminate cold-start handshake latency.|
|`acquire_timeout`|3 seconds|Binds queue waiting time; fails fast rather than piling up blocked HTTP requests.|
|`idle_timeout`|10 minutes|Automatically closes and reaps connections during low-traffic periods.|
|`max_lifetime`|30 minutes|Recycles physical sockets periodically to balance connections across database cluster nodes.|

### Connection Pool Configuration and Sizing Discipline

Improperly configured connection pools cause database exhaustion or catastrophic connection timeouts during traffic spikes. The connection pool must be configured explicitly based on hardware constraints and downstream server capacity.

The following configuration demonstrates production pool initialization using `PgPoolOptions`:

```rust
use sqlx::postgres::{PgPool, PgPoolOptions};
use std::time::Duration;
use anyhow::{Context, Result};

pub struct DatabaseConfig {
    pub database_url: String,
    pub max_connections: u32,
    pub min_connections: u32,
    pub connect_timeout: Duration,
    pub acquire_timeout: Duration,
    pub idle_timeout: Duration,
    pub max_lifetime: Duration,
}

pub async fn initialize_connection_pool(config: &DatabaseConfig) -> Result<PgPool> {
    PgPoolOptions::new()
        .max_connections(config.max_connections)
        .min_connections(config.min_connections)
        .acquire_timeout(config.acquire_timeout)
        .idle_timeout(Some(config.idle_timeout))
        .max_lifetime(Some(config.max_lifetime))
        .test_before_acquire(true)
        .connect(&config.database_url)
        .await
        .with_context(|| {
            format!("Failed to initialize PostgreSQL connection pool against target database")
        })
}
```

#### Pool Sizing Principles

A common fallacy among engineers transitioning from thread-per-request architectures is allocating hundreds of connections per microservice instance. In PostgreSQL, each active connection corresponds to a dedicated operating system process on the database host. Excessive connections trigger severe CPU context-switching overhead, memory thrashing, and lock contention on PostgreSQL internal catalogs.

A resilient baseline sizing formula for PostgreSQL connection pools is:

\text{Max Connections} = (\text{Database CPU Cores} \times 2) + \text{Effective Spindle / Disk Count}

For an asynchronous Rust microservice backed by an 8-core PostgreSQL server with solid-state storage, a pool of 20 to 30 connections per service instance frequently delivers higher aggregate throughput and lower tail latencies than a pool of 200 unconstrained connections.

## 3. Compile-Time Query Verification and Offline Preparation

The definitive feature of SQLx is compile-time SQL verification via the `query!` and `query_as!` macro family.

### How Compile-Time Verification Functions

When the Rust compiler invokes `sqlx::query!`, the following compilation pipeline executes:

1. **Macro Expansion**: The macro extracts the raw SQL string literal and its bound parameter arguments.
2. **Database Schema Reflection**: The macro connects to the database identified by the `DATABASE_URL` environment variable.
3. **Prepared Statement Analysis**: SQLx issues a `PREPARE` statement over the connection. PostgreSQL parses the query, plans execution, and validates:
    - Does the referenced table exist?
    - Do the targeted columns exist in the catalog?
    - Are the data types of query parameters compatible with column schemas?
4. **Nullability Inference**: SQLx inspects the PostgreSQL catalog metadata to determine if columns in the output record are marked `NOT NULL`.
    - If a column is `NOT NULL`, SQLx maps the field to a concrete type (such as `i64`, `String`, or `DateTime<Utc>`).
    - If a column is nullable, SQLx enforces type safety by wrapping the field in an `Option<T>` (such as `Option<String>`).
5. **Machine Code Generation**: If verification succeeds, the macro generates specialized, strongly-typed row decoding code. If verification fails, `rustc` halts compilation and outputs an explicit error message with source code line spans.

Consider the following compile-time error triggered when a developer misspells a column name:

```
error: no column found for name: severty
  --> infra/src/postgres.rs:48:9
   |
48 | /         sqlx::query!(
49 | |             r#"
50 | |             SELECT id, device_id, severty, payload, recorded_at
51 | |             FROM telemetry_events
52 | |             WHERE id = $1
53 | |             "#,
54 | |             event_id
55 | |         )
   | |_________^
   |
   = help: did you mean `severity`?
```

The error is caught during local compilation and continuous integration checks, completely eliminating runtime column-lookup exceptions.

### Offline Preparation with `sqlx-data.json`

A frequent objection to compile-time database checking is CI/CD build environments: running `cargo build` in a deployment pipeline should not require an active, running PostgreSQL database instance.

SQLx solves this through **offline mode**:

1. **Local Metadata Capture**: During development against a local or Dockerized database, the engineer executes:

```bash
cargo sqlx prepare -- --all-targets
```

1. **Cache Generation**: SQLx executes all workspace queries against the development database and serializes the resulting schema metadata, type signatures, and nullability flags into a version-controlled file: `sqlx-data.json` (or `.sqlx/` directory).
2. **Air-Gapped Compilation**: In CI/CD pipelines or Docker container build stages, developers set the environment variable:

```bash
export SQLX_OFFLINE=true
```

When `SQLX_OFFLINE=true` is present, `sqlx::query!` skips network socket connection attempts and verifies all queries against the static `sqlx-data.json` file. If a developer alters a SQL query in code without updating the offline cache, compilation fails, ensuring that checked-in code and verified schema definitions remain synchronized.

## 4. Implementing the Hexagonal Repository Pattern

In Chapter 7, we established our Clean/Hexagonal domain boundaries. The core domain layer defines interfaces (driven ports) without knowledge of transport protocols, third-party libraries, or database drivers. The persistence layer implements these ports as infrastructure adapters.

### Domain Layer Contract (`core`)

The domain defines the `TelemetryRecord` entity and the asynchronous `TelemetryRepository` trait using pure standard library and domain types:

```rust
use async_trait::async_trait;
use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use thiserror::Error;
use uuid::Uuid;

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub enum SeverityLevel {
    Debug,
    Info,
    Warning,
    Critical,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TelemetryRecord {
    pub id: Uuid,
    pub device_id: String,
    pub severity: SeverityLevel,
    pub metric_payload: serde_json::Value,
    pub recorded_at: DateTime<Utc>,
}

#[derive(Debug, Error)]
pub enum RepositoryError {
    #[error("Database operational failure: {0}")]
    StorageEngine(String),

    #[error("Entity not found for identifier: {0}")]
    NotFound(String),

    #[error("Unique constraint violation on field: {0}")]
    Conflict(String),
}

#[async_trait]
pub trait TelemetryRepository: Send + Sync {
    async fn insert(&self, record: &TelemetryRecord) -> Result<(), RepositoryError>;
    async fn find_by_id(&self, id: Uuid) -> Result<Option<TelemetryRecord>, RepositoryError>;
    async fn list_by_device(
        &self,
        device_id: &str,
        limit: i64,
    ) -> Result<Vec<TelemetryRecord>, RepositoryError>;
}
```

### Infrastructure PostgreSQL Adapter (`infra`)

In the infrastructure crate, we implement `TelemetryRepository` using `sqlx::PgPool`. We also map our domain enum `SeverityLevel` to a native PostgreSQL custom `ENUM` type using `#[derive(sqlx::Type)]`.

```rust
use async_trait::async_trait;
use chrono::{DateTime, Utc};
use sqlx::{postgres::PgRow, PgPool, Row};
use uuid::Uuid;
use crate::domain::{
    RepositoryError, SeverityLevel, TelemetryRecord, TelemetryRepository,
};

// Map domain enum to native PostgreSQL ENUM ('debug', 'info', 'warning', 'critical')
#[derive(Debug, Clone, Copy, sqlx::Type)]
#[sqlx(type_name = "telemetry_severity", rename_all = "lowercase")]
pub enum PgSeverityLevel {
    Debug,
    Info,
    Warning,
    Critical,
}

impl From<SeverityLevel> for PgSeverityLevel {
    fn from(level: SeverityLevel) -> Self {
        match level {
            SeverityLevel::Debug => PgSeverityLevel::Debug,
            SeverityLevel::Info => PgSeverityLevel::Info,
            SeverityLevel::Warning => PgSeverityLevel::Warning,
            SeverityLevel::Critical => PgSeverityLevel::Critical,
        }
    }
}

impl From<PgSeverityLevel> for SeverityLevel {
    fn from(pg_level: PgSeverityLevel) -> Self {
        match pg_level {
            PgSeverityLevel::Debug => SeverityLevel::Debug,
            PgSeverityLevel::Info => SeverityLevel::Info,
            PgSeverityLevel::Warning => SeverityLevel::Warning,
            PgSeverityLevel::Critical => SeverityLevel::Critical,
        }
    }
}

pub struct PgTelemetryRepository {
    pool: PgPool,
}

impl PgTelemetryRepository {
    pub fn new(pool: PgPool) -> Self {
        Self { pool }
    }
}

#[async_trait]
impl TelemetryRepository for PgTelemetryRepository {
    async fn insert(&self, record: &TelemetryRecord) -> Result<(), RepositoryError> {
        let pg_severity = PgSeverityLevel::from(record.severity.clone());

        sqlx::query!(
            r#"
            INSERT INTO telemetry_events (id, device_id, severity, metric_payload, recorded_at)
            VALUES ($1, $2, $3, $4, $5)
            "#,
            record.id,
            record.device_id,
            pg_severity as PgSeverityLevel,
            record.metric_payload,
            record.recorded_at
        )
        .execute(&self.pool)
        .await
        .map_err(|err| match err {
            sqlx::Error::Database(db_err) if db_err.is_unique_violation() => {
                RepositoryError::Conflict(format!("Record ID already exists: {}", record.id))
            }
            other => RepositoryError::StorageEngine(other.to_string()),
        })?;

        Ok(())
    }

    async fn find_by_id(&self, id: Uuid) -> Result<Option<TelemetryRecord>, RepositoryError> {
        let maybe_row = sqlx::query!(
            r#"
            SELECT 
                id, 
                device_id, 
                severity as "severity: PgSeverityLevel", 
                metric_payload, 
                recorded_at
            FROM telemetry_events
            WHERE id = $1
            "#,
            id
        )
        .fetch_optional(&self.pool)
        .await
        .map_err(|err| RepositoryError::StorageEngine(err.to_string()))?;

        let record = maybe_row.map(|row| TelemetryRecord {
            id: row.id,
            device_id: row.device_id,
            severity: row.severity.into(),
            metric_payload: row.metric_payload,
            recorded_at: row.recorded_at,
        });

        Ok(record)
    }

    async fn list_by_device(
        &self,
        device_id: &str,
        limit: i64,
    ) -> Result<Vec<TelemetryRecord>, RepositoryError> {
        let rows = sqlx::query!(
            r#"
            SELECT 
                id, 
                device_id, 
                severity as "severity: PgSeverityLevel", 
                metric_payload, 
                recorded_at
            FROM telemetry_events
            WHERE device_id = $1
            ORDER BY recorded_at DESC
            LIMIT $2
            "#,
            device_id,
            limit
        )
        .fetch_all(&self.pool)
        .await
        .map_err(|err| RepositoryError::StorageEngine(err.to_string()))?;

        let records = rows
            .into_iter()
            .map(|row| TelemetryRecord {
                id: row.id,
                device_id: row.device_id,
                severity: row.severity.into(),
                metric_payload: row.metric_payload,
                recorded_at: row.recorded_at,
            })
            .collect();

        Ok(records)
    }
}
```

Notice the syntax: `severity as "severity: PgSeverityLevel"`. This is SQLx’s type override annotation. Because SQL custom enums require mapping to a specific Rust structure, this annotation instructs the macro compiler to decode the PostgreSQL column directly into our typed `PgSeverityLevel` enum.

### Wiring the Repository into Axum's Application State

To close the loop with the Axum microservice created in Chapter 7, `PgTelemetryRepository` is instantiated once during service initialization and wrapped in an `Arc<dyn TelemetryRepository>` within `AppState`:

```rust
use std::sync::Arc;
use crate::domain::TelemetryRepository;
use crate::infra::postgres::PgTelemetryRepository;
use sqlx::PgPool;

pub struct AppState {
    pub repository: Arc<dyn TelemetryRepository>,
}

pub fn build_app_state(pool: PgPool) -> AppState {
    let pg_repo = PgTelemetryRepository::new(pool);
    AppState {
        repository: Arc::new(pg_repo),
    }
}
```

Axum route handlers extract `State(state)` and call repository methods through the trait contract, remaining completely decoupled from the underlying database driver.

## 5. Transactional Rigor, RAII Rollback, and Isolation Guarantees

In financial ledgers, telemetry batch processing, and state transitions, multiple relational updates must execute atomically. If an intermediate write fails, partial state must not persist.

### RAII-Driven Deterministic Rollback

In dynamic scripting languages, transactions are traditionally managed through explicit `try...finally` blocks or context managers (`with transaction:`). If an unhandled exception or thread termination interrupts the block, developers must ensure that rollback handlers execute cleanly.

Rust leverages its Resource Acquisition Is Initialization (RAII) memory model to make transactional rollback deterministic and leak-proof.

```rust
use sqlx::{PgPool, Postgres, Transaction};
use uuid::Uuid;
use crate::domain::{RepositoryError, TelemetryRecord};

pub async fn ingest_telemetry_batch(
    pool: &PgPool,
    records: &[TelemetryRecord],
) -> Result<(), RepositoryError> {
    // 1. Begin a dedicated database transaction
    let mut tx: Transaction<'_, Postgres> = pool
        .begin()
        .await
        .map_err(|e| RepositoryError::StorageEngine(e.to_string()))?;

    for record in records {
        let pg_severity = crate::infra::postgres::PgSeverityLevel::from(record.severity.clone());

        // 2. Execute statements within the mutable transaction reference
        let result = sqlx::query!(
            r#"
            INSERT INTO telemetry_events (id, device_id, severity, metric_payload, recorded_at)
            VALUES ($1, $2, $3, $4, $5)
            "#,
            record.id,
            record.device_id,
            pg_severity as crate::infra::postgres::PgSeverityLevel,
            record.metric_payload,
            record.recorded_at
        )
        .execute(&mut *tx)
        .await;

        // If any insertion fails, the '?' operator immediately returns from the function
        if let Err(err) = result {
            return Err(RepositoryError::StorageEngine(err.to_string()));
            // TRANSACTION DROPPED HERE: Rollback is dispatched automatically!
        }
    }

    // 3. Explicit commitment consumes the transaction struct
    tx.commit()
        .await
        .map_err(|e| RepositoryError::StorageEngine(e.to_string()))?;

    Ok(())
}
```

#### The RAII Rollback Mechanism

In the function above, `tx` owns the underlying transaction lifecycle. Notice what happens if an error occurs on the 50th record in a 100-record batch:

1. The expression returns `Err(...)` immediately.
2. Local variables in the function scope unwind.
3. The destructor for `Transaction<'_, Postgres>` triggers its `Drop` implementation.
4. If `commit()` was not explicitly called, the `Drop` implementation spawns a non-blocking asynchronous message or issues a synchronous wire protocol `ROLLBACK` command to the PostgreSQL server.
5. The connection is rolled back to a clean state and safely returned to the `PgPool`.

It is syntactically impossible to accidentally commit a partial transaction or leave a connection locked in an uncommitted transaction state.

## 6. Embedded Schema Migrations and Zero-Downtime Evolution

Database schemas are not static; they evolve continuously alongside application business logic. Managing schema changes through ad-hoc manual scripts or external CLI tools introduces synchronization drift across development, staging, and production environments.

### Embedded Compile-Time Migrations

SQLx incorporates an embedded migration engine that compiles SQL migration files directly into the compiled application binary.

#### Migration Directory Structure

Migrations reside in a dedicated directory within the repository:

```
migrations/
├── 20261201000001_create_telemetry_schema.sql
└── 20261201000002_add_telemetry_indexes.sql
```

The initial migration script defines schemas, native enums, and tables:

```sql
-- migrations/20261201000001_create_telemetry_schema.sql

CREATE TYPE telemetry_severity AS ENUM ('debug', 'info', 'warning', 'critical');

CREATE TABLE IF NOT EXISTS telemetry_events (
    id UUID PRIMARY KEY,
    device_id VARCHAR(64) NOT NULL,
    severity telemetry_severity NOT NULL,
    metric_payload JSONB NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL
);

-- Index for temporal range scans per device
CREATE INDEX IF NOT EXISTS idx_telemetry_device_recorded 
ON telemetry_events (device_id, recorded_at DESC);
```

#### Programmatic Migration Execution at Startup

Using the `sqlx::migrate!()` macro, the entire migration history is read from disk at compile time and embedded directly into the binary's read-only data segment (`.rodata`). The application can execute pending migrations upon startup before listening for HTTP traffic:

```rust
use sqlx::PgPool;
use tracing::info;
use anyhow::{Context, Result};

pub async fn run_database_migrations(pool: &PgPool) -> Result<()> {
    info!("Running pending PostgreSQL database migrations...");

    // Embeds migrations from the './migrations' folder into the binary
    sqlx::migrate!("./migrations")
        .run(pool)
        .await
        .context("Failed to apply embedded database migrations")?;

    info!("Database migrations executed successfully. Schema is up to date.");
    Ok(())
}
```

When `run(pool)` executes, SQLx acquires an exclusive PostgreSQL advisory lock, creates a tracking table named `_sqlx_migrations` (if not already present), calculates SHA-384 checksums for each migration script, verifies that previously applied scripts have not been modified, and applies unexecuted migrations sequentially inside individual transactions.

### Zero-Downtime Migration Patterns (Expand/Contract)

In continuous deployment pipelines where new application versions deploy while older versions remain active, schema modifications must follow the **Expand/Contract** design pattern:

1. **Phase 1: Expand (Non-breaking)**: Add new columns as nullable or with default values. Deploy code version V2 that writes to both old and new columns while reading from the old column.
2. **Phase 2: Transition (Backfill and Switch)**: Asynchronously backfill historical records from old columns to new columns. Update application reads to target the new column.
3. **Phase 3: Contract (Cleanup)**: Once all instances are running V2 and older versions are retired, apply a migration removing deprecated columns, triggers, or legacy indexes.

By ensuring that migrations executed via `sqlx::migrate!()` only introduce backward-compatible schema additions (Phase 1), teams achieve zero-downtime rolling container updates without terminating active client traffic.

## 7. Integration Testing Architecture with Ephemeral Containers

While unit tests isolate business logic using mock implementations of the `TelemetryRepository` trait, persistence adapters must be tested against an actual PostgreSQL engine. Testing against in-memory SQLite mocks is an anti-pattern: SQLite does not support PostgreSQL native enums, JSONB containment operators (`@>`), or identical transaction concurrency semantics.

### Real PostgreSQL Testing with `testcontainers-rs`

Modern Rust persistence testing uses containerized integration test harnesses via `testcontainers-rs`. An ephemeral PostgreSQL container spins up automatically, applies all embedded migrations, executes test assertions, and tears down cleanly upon completion.

```rust
#[cfg(test)]
mod tests {
    use super::*;
    use testcontainers::runners::AsyncRunner;
    use testcontainers_modules::postgres::Postgres;
    use sqlx::postgres::PgPoolOptions;
    use uuid::Uuid;
    use chrono::Utc;
    use crate::domain::{SeverityLevel, TelemetryRecord, TelemetryRepository};

    #[tokio::test]
    async fn test_pg_repository_insert_and_retrieval() {
        // 1. Spin up an ephemeral PostgreSQL Docker container
        let node = Postgres::default()
            .with_tag("16-alpine")
            .start()
            .await
            .expect("Failed to start PostgreSQL testcontainer");

        let host_port = node
            .get_host_port_ipv4(5432)
            .await
            .expect("Failed to resolve mapped Postgres port");

        let connection_string = format!(
            "postgres://postgres:postgres@127.0.0.1:{}/postgres",
            host_port
        );

        // 2. Connect pool to the ephemeral container
        let pool = PgPoolOptions::new()
            .max_connections(5)
            .connect(&connection_string)
            .await
            .expect("Failed to connect to test container database");

        // 3. Run embedded migrations to initialize schema
        sqlx::migrate!("./migrations")
            .run(&pool)
            .await
            .expect("Failed to apply migrations to test database");

        let repo = PgTelemetryRepository::new(pool);

        // 4. Construct test entity
        let record = TelemetryRecord {
            id: Uuid::new_v4(),
            device_id: "edge-sensor-alpha".to_string(),
            severity: SeverityLevel::Warning,
            metric_payload: serde_json::json!({
                "temperature": 84.5,
                "voltage": 3.29,
                "status": "warning_threshold"
            }),
            recorded_at: Utc::now(),
        };

        // 5. Execute repository operations
        repo.insert(&record).await.expect("Insert operation failed");

        let fetched = repo
            .find_by_id(record.id)
            .await
            .expect("Find query failed")
            .expect("Record was not found in database");

        assert_eq!(fetched.id, record.id);
        assert_eq!(fetched.device_id, "edge-sensor-alpha");
        assert_eq!(fetched.severity, SeverityLevel::Warning);
        assert_eq!(
            fetched.metric_payload["temperature"],
            84.5
        );
    }
}
```

This testing pattern guarantees that queries, type conversions, and migration scripts are validated against authentic PostgreSQL execution planners, ensuring absolute reliability before deploying to production.

## 8. Summary of Architectural Principles

1. **Direct SQL Over Dynamic Indirection**: Relational databases are specialized execution engines; write clear, explicit SQL rather than navigating opaque ORM abstractions.
2. **Compile-Time Schema Verification**: Use `sqlx::query!` and `sqlx::query_as!` to catch column name mismatches, syntax errors, and nullability conflicts during compilation.
3. **Offline Compilation Fidelity**: Enforce `SQLX_OFFLINE=true` and maintain version-controlled `sqlx-data.json` artifacts to keep CI/CD pipelines reproducible and decoupled from live networks.
4. **Non-Blocking Resource Pooling**: Configure `PgPool` sizing using hardware-constrained concurrency boundaries rather than unconstrained thread-per-request allocations.
5. **Deterministic RAII Transactions**: Leverage Rust’s ownership and `Drop` semantics to guarantee that interrupted transactions automatically roll back, preventing partial data corruption.
6. **Embedded Continuous Migrations**: Package SQL migration files into the compiled binary via `sqlx::migrate!()` to maintain zero-drift schema parity across deployment environments.