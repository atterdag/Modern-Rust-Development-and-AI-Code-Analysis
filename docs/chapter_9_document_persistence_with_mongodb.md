---
title: "Chapter 9: Document Persistence with MongoDB"
subtitle: "Asynchronous Document Storage, BSON Serialization, and Polyglot Persistence Architecture"
aliases:
  - "Chapter 9"
description: "Adds MongoDB alongside PostgreSQL for polyglot persistence: BSON modeling with Serde, cursor streaming, optimistic concurrency control and aggregation pipelines for analytical rollups."
type: "chapter"
chapter: 9
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
primary_domain: "Document Databases"
reading_order: 11
previous: "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
next: "[[chapter_10_event-driven_streaming_with_apache_kafka|Chapter 10]]"
prerequisites:
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
recommended_prerequisites:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
assumed_knowledge:
  - "Document database concepts"
  - "Basic MongoDB usage"
learning_objectives:
  - "Decide which data belongs in relational versus document storage"
  - "Configure the asynchronous MongoDB driver and connection pool"
  - "Model BSON documents with custom Serde serializers"
  - "Stream large result sets with cursors without exhausting memory"
  - "Apply optimistic concurrency control and aggregation pipelines"
key_concepts:
  - "[[BSON]]"
  - "[[Cursor Streaming]]"
  - "[[Optimistic Concurrency Control]]"
technologies:
  - "mongodb (Rust driver)"
  - "bson"
  - "serde"
  - "testcontainers-rs"
deliverable: "The MongoTelemetryRepository storing semi-structured payloads and running analytical rollups alongside PostgreSQL."
artifacts:
  - "MongoTelemetryRepository"
milestone_gate: "Gate 3: Data & Services Mastery (after Chapter 10)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
external_resources: []
tags:
  - "chapter"
  - "part-3"
---

# Chapter 9: Document Persistence with MongoDB — Asynchronous Document Storage, BSON Serialization, and Polyglot Persistence Architecture

In Chapter 8, the telemetry platform introduced relational persistence through PostgreSQL and SQLx, establishing compile-time query verification, strict foreign-key integrity, and ACID transactional guarantees. However, real-world distributed telemetry streams rarely conform entirely to rigid, normalized tabular schemas. Production telemetry regularly ingests diverse, semi-structured data: arbitrary hardware sensor readings, nested operating system diagnostic state, dynamic runtime environment flags, and polymorphic crash dumps.

Attempting to force highly volatile, deeply nested, or rapidly mutating diagnostic payloads into normalized relational tables induces severe operational penalties: continuous schema migrations, costly relational joins across sparse tables, and table fragmentation. Conversely, discarding relational integrity altogether sacrifices essential transactional invariants for identity management, billing, and system tenancy.

Industrial systems resolve this tension through **polyglot persistence**. Rather than mandating a single storage paradigm across an entire enterprise codebase, the system partitions persistence boundaries according to data characteristics and access patterns. While PostgreSQL anchors structured entity registries and transactional state, MongoDB serves as a high-throughput, horizontally scalable document store for voluminous, schema-flexible telemetry logs, analytical time-series traces, and polymorphic diagnostic trees.

This chapter establishes how to implement production-grade, asynchronous document persistence in Rust using the official MongoDB driver. It demonstrates how to integrate document storage cleanly into the Hexagonal/Clean Architecture established in Chapter 7, model domain entities with Binary JSON (BSON) and Serde, stream large-scale document collections without memory bloat, enforce optimistic concurrency control, construct high-performance aggregation pipelines, and execute isolated integration tests.

## 1. The Polyglot Data Tier: Architectural Rationale and Boundary Design

Polyglot persistence is not merely the accidental accumulation of multiple databases; it is a deliberate architectural partitioning where distinct storage technologies back distinct domain concerns. In a clean, hexagonal architecture, domain business logic remains completely agnostic of the physical storage engine. The application coordinates persistence through secondary ports (Rust traits), while infrastructure crates provide concrete adapter implementations.

The structural division between relational and document storage reflects fundamental differences in access patterns, data volatility, and consistency requirements:

|   |   |   |
|---|---|---|
|Persistence Dimension|PostgreSQL (Relational Tier - Chapter 8)|MongoDB (Document Tier - Chapter 9)|
|**Primary Domain Model**|Tenants, Devices, Configuration, Access Control|Telemetry Payloads, Diagnostic Logs, Sensor Traces|
|**Schema Invariant**|Rigid, normalized, compile-time verified schemas|Flexible, semi-structured, evolving document schemas|
|**Write Velocity**|Low-to-medium velocity, strict multi-row ACID transactions|High-velocity streaming ingestion, single-document atomicity|
|**Query Mechanism**|Complex multi-table relational joins, SQL aggregates|Document retrieval by key/time, streaming aggregation pipelines|
|**Storage Layout**|Row-oriented tabular heap pages with index pointers|Binary JSON (BSON) documents, indexed hierarchical trees|
|**Failure Envelope**|Transaction rollback preserves cross-entity consistency|Isolated document insertion failure; high write throughput|

### Domain Port Decoupling in the Workspace

To preserve clean architectural boundaries, the `domain` crate defines separate repository interfaces for relational and document capabilities. This prevents infrastructure-specific types (such as SQLx connection handles or MongoDB collection descriptors) from leaking into the core application logic.

The domain model distinguishes between core telemetry metadata (which may require relational indexing and foreign-key ties to a registered device) and the raw, polymorphic diagnostic payload:

```rust
// crates/domain/src/telemetry_document.rs

use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use uuid::Uuid;

use crate::telemetry::DeviceId;

/// Unique identifier for an ingested document.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct DocumentId(pub Uuid);

impl DocumentId {
    pub fn new() -> Self {
        Self(Uuid::new_v4())
    }
}

impl Default for DocumentId {
    fn default() -> Self {
        Self::new()
    }
}

/// Dynamic, semi-structured diagnostic attributes that vary across sensor models.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(transparent)]
pub struct DynamicPayload {
    pub fields: HashMap<String, serde_json::Value>,
}

/// The core domain entity representing a persisted telemetry document.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct TelemetryDocument {
    pub id: DocumentId,
    pub device_id: DeviceId,
    pub timestamp: DateTime<Utc>,
    pub schema_version: u32,
    pub payload: DynamicPayload,
    pub tags: Vec<String>,
    pub version: u64, // Optimistic concurrency control revision
}

/// Asynchronous domain port for document persistence.
/// Pure Rust trait defined independently of the physical MongoDB driver.
#[async_trait::async_trait]
pub trait TelemetryDocumentRepository: Send + Sync {
    async fn insert(&self, doc: &TelemetryDocument) -> Result<(), DocumentRepositoryError>;
    
    async fn insert_batch(&self, docs: &[TelemetryDocument]) -> Result<usize, DocumentRepositoryError>;
    
    async fn find_by_id(&self, id: DocumentId) -> Result<Option<TelemetryDocument>, DocumentRepositoryError>;
    
    async fn update_with_occ(&self, doc: &TelemetryDocument) -> Result<(), DocumentRepositoryError>;
    
    async fn stream_by_device(
        &self, 
        device_id: DeviceId, 
        start: DateTime<Utc>, 
        end: DateTime<Utc>
    ) -> Result<Box<dyn futures_util::Stream<Item = Result<TelemetryDocument, DocumentRepositoryError>> + Send + Unpin>, DocumentRepositoryError>;
}

/// Domain errors occurring within document persistence operations.
#[derive(Debug, thiserror::Error)]
pub enum DocumentRepositoryError {
    #[error("Document not found: {0:?}")]
    NotFound(DocumentId),

    #[error("Optimistic concurrency conflict on document {0:?}: expected version {1}")]
    ConcurrencyConflict(DocumentId, u64),

    #[error("Duplicate document key detected: {0}")]
    DuplicateKey(String),

    #[error("Underlying driver or storage failure: {0}")]
    Storage(#[source] anyhow::Error),

    #[error("BSON serialization or deserialization error: {0}")]
    Serialization(String),
}
```

## 2. The MongoDB Rust Driver Topology and Asynchronous Connection Architecture

The official `mongodb` crate is built from the ground up for asynchronous Rust and integrates natively with the Tokio runtime. It does not wrap a blocking C driver (`libmongoc`), but instead provides a pure Rust implementation of the MongoDB Wire Protocol, client topology discovery, and connection pool management.

### Driver Client Hierarchy

The driver organizes database access through a clear three-tier hierarchy:

1. `**mongodb::Client**`: The top-level client handle. It encapsulates the underlying TCP connection pools, asynchronous background monitor tasks, replica set topology listeners, and server discovery logic. Internally, `Client` wraps its state in an `Arc`, making client cloning extremely cheap and fully thread-safe (`Send + Sync`).
2. `**mongodb::Database**`: A logical handle to a distinct MongoDB database. Like `Client`, it is a lightweight, cheap-to-clone wrapper.
3. `**mongodb::Collection<T>**`: A strongly typed handle to an individual collection of documents. The generic parameter `T` denotes the target Rust struct representing document records, automating compile-time serialization and deserialization via Serde.

```
       +-------------------------------------------------------+
       |                   mongodb::Client                     |
       |  - Background Topology Monitor (Tokio Task)           |
       |  - Server Discovery & Heartbeat Monitoring            |
       |  - Connection Pool (Min/Max Idle, In-flight TCP)      |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |                  mongodb::Database                    |
       |  - Named logical workspace ("telemetry_store")         |
       |  - Database-level Read & Write Concerns               |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |             mongodb::Collection<DocRecord>            |
       |  - Strongly typed BSON <-> Serde mapping              |
       |  - Collection-level Indexing & CRUD Operations        |
       +-------------------------------------------------------+
```

### Connection Pool Configuration and Resilience

Creating a `Client` requires configuring operational thresholds such as connection pool bounds, heartbeat intervals, and durability concerns. In a microservice setting, misconfigured connection pools can starve Tokio runtime worker threads or overwhelm database cluster nodes during load spikes:

```rust
// crates/infra/src/mongo/client.rs

use mongodb::options::{
    ClientOptions, Compressor, ReadConcern, SelectionCriteria, 
    WriteConcern, Acknowledgment
};
use mongodb::Client;
use std::time::Duration;

#[derive(Debug, Clone)]
pub struct MongoConfig {
    pub connection_uri: String,
    pub database_name: String,
    pub min_pool_size: u32,
    pub max_pool_size: u32,
    pub connect_timeout: Duration,
    pub server_selection_timeout: Duration,
}

impl Default for MongoConfig {
    fn default() -> Self {
        Self {
            connection_uri: "mongodb://127.0.0.1:27017".to_string(),
            database_name: "telemetry_pipeline".to_string(),
            min_pool_size: 10,
            max_pool_size: 100,
            connect_timeout: Duration::from_secs(5),
            server_selection_timeout: Duration::from_secs(3),
        }
    }
}

pub async fn create_mongo_client(config: &MongoConfig) -> Result<Client, mongodb::error::Error> {
    let mut options = ClientOptions::parse(&config.connection_uri).await?;
    
    // Set connection pool boundaries to prevent socket exhaustion
    options.min_pool_size = Some(config.min_pool_size);
    options.max_pool_size = Some(config.max_pool_size);
    options.connect_timeout = Some(config.connect_timeout);
    options.server_selection_timeout = Some(config.server_selection_timeout);

    // Enable network wire compression to minimize network I/O overhead
    options.compressors = Some(vec![
        Compressor::Zstd { level: Some(3) },
        Compressor::Snappy,
    ]);

    // Configure write durability: require majority replica acknowledgment
    let write_concern = WriteConcern::builder()
        .w(Acknowledgment::Majority)
        .w_timeout(Duration::from_secs(5))
        .journal(true)
        .build();
    options.write_concern = Some(write_concern);

    // Configure read consistency: read committed data to avoid dirty reads
    options.read_concern = Some(ReadConcern::majority());

    // Construct the thread-safe asynchronous client
    let client = Client::with_options(options)?;
    
    // Verify connectivity by running a lightweight ping command against admin
    let admin_db = client.database("admin");
    admin_db
        .run_command(mongodb::bson::doc! { "ping": 1 }, None)
        .await?;

    tracing::info!(
        database = %config.database_name,
        min_pool = config.min_pool_size,
        max_pool = config.max_pool_size,
        "Connected to MongoDB cluster with verified ping"
    );

    Ok(client)
}
```

## 3. BSON Data Modeling and Compile-Time Serde Integration

MongoDB stores records as **BSON** (Binary JSON), a binary-encoded serialization format that expands standard JSON to include explicit data types such as 64-bit integers (`int64`), raw byte buffers (`binData`), 64-bit UTC timestamps, and 12-byte ObjectIDs. The official `bson` crate provides seamless, bidirectional interoperability with Rust structs through Serde.

### The Identity Dilemma: `ObjectId` versus UUID

A standard MongoDB collection assigns each document an `_id` field of type `ObjectId` (a 12-byte binary representation containing a 4-byte Unix timestamp, 5-byte random value, and 3-byte incrementing counter). However, enterprise domain layers frequently adopt 16-byte UUIDs (UUIDv4 or UUIDv7) as clean, technology-neutral identifiers.

The persistence adapter must bridge this gap cleanly. We can either:

1. Preserve UUIDs natively in MongoDB as BSON binary subtypes (`BinarySubtype::Uuid`).
2. Map domain UUIDs directly into the MongoDB `_id` primary key using custom Serde converters.

Using standard stringified or binary UUIDs as the `_id` field guarantees that our domain entity identity remains invariant whether the entity resides in memory, in a PostgreSQL relational row, or in a MongoDB document.

### Temporal Precision: `bson::DateTime` vs `chrono::DateTime<Utc>`

A frequent pitfall for engineers transitioning from Python or Go is date precision mismatch. Standard Rust `chrono::DateTime<Utc>` supports nanosecond precision (10^{-9} seconds). However, the BSON specification defines dates as signed 64-bit integers representing milliseconds (10^{-3} seconds) since the Unix epoch.

Directly serializing a `chrono::DateTime` without formatting can cause truncation or serialize as an unexpected nested subdocument. Using the `bson::serde_helpers::chrono_datetime_as_bson_datetime` module ensures deterministic, millisecond-accurate conversion:

```rust
// crates/infra/src/mongo/model.rs

use chrono::{DateTime, Utc};
use mongodb::bson::{doc, Document};
use serde::{Deserialize, Serialize};
use serde::de::Error as _;
use std::collections::HashMap;
use uuid::Uuid;

use crate::domain::telemetry::{DeviceId, DocumentId, DynamicPayload, TelemetryDocument};

/// Infrastructure-level document representation directly mapped to the BSON schema.
/// Decoupled from the domain entity to isolate database-specific annotations.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MongoTelemetryRecord {
    /// MongoDB primary key mapped from domain DocumentId
    #[serde(rename = "_id")]
    pub id: String,

    /// Indexed device identity
    pub device_id: String,

    /// Persisted as a native BSON UTC datetime (millisecond precision)
    #[serde(with = "mongodb::bson::serde_helpers::chrono_datetime_as_bson_datetime")]
    pub timestamp: DateTime<Utc>,

    /// Schema migration tracking
    pub schema_version: u32,

    /// Arbitrary, dynamic sensor attributes stored directly as BSON subdocuments
    pub payload: Document,

    /// Categorical tags for fast array-contains indexing
    pub tags: Vec<String>,

    /// Optimistic concurrency control revision counter
    pub version: u64,
}

impl MongoTelemetryRecord {
    /// Convert from domain model to infrastructure document
    pub fn from_domain(domain: &TelemetryDocument) -> Result<Self, mongodb::bson::ser::Error> {
        // Convert the dynamic serde_json::Value map into a native BSON document
        let bson_payload = mongodb::bson::to_document(&domain.payload.fields)?;

        Ok(Self {
            id: domain.id.0.to_string(),
            device_id: domain.device_id.0.to_string(),
            timestamp: domain.timestamp,
            schema_version: domain.schema_version,
            payload: bson_payload,
            tags: domain.tags.clone(),
            version: domain.version,
        })
    }

    /// Convert from infrastructure document back into clean domain entity
    pub fn into_domain(self) -> Result<TelemetryDocument, mongodb::bson::de::Error> {
        let json_fields: HashMap<String, serde_json::Value> = 
            mongodb::bson::from_document(self.payload)?;

        let doc_uuid = Uuid::parse_str(&self.id)
            .map_err(|e| mongodb::bson::de::Error::custom(format!("Invalid UUID in _id: {e}")))?;
            
        let dev_uuid = Uuid::parse_str(&self.device_id)
            .map_err(|e| mongodb::bson::de::Error::custom(format!("Invalid UUID in device_id: {e}")))?;

        Ok(TelemetryDocument {
            id: DocumentId(doc_uuid),
            device_id: DeviceId(dev_uuid),
            timestamp: self.timestamp,
            schema_version: self.schema_version,
            payload: DynamicPayload { fields: json_fields },
            tags: self.tags,
            version: self.version,
        })
    }
}
```

## 4. Implementing the Domain Document Repository

With client pooling and BSON mapping established, we implement the `TelemetryDocumentRepository` port in our infrastructure crate. This adapter encapsulates atomic writes, bulk ingestion, query generation, and streaming reads.

### Atomic Inserts and High-Throughput Bulk Operations

High-velocity telemetry requires efficient single-document writes alongside high-throughput bulk insertions:

```rust
// crates/infra/src/mongo/repository.rs

use async_trait::async_trait;
use chrono::{DateTime, Utc};
use futures_util::stream::{StreamExt, TryStreamExt};
use mongodb::bson::{doc, Document};
use mongodb::options::{FindOptions, IndexOptions, InsertManyOptions, UpdateOptions};
use mongodb::{Collection, Database, IndexModel};
use std::sync::Arc;

use crate::domain::telemetry::{
    DeviceId, DocumentId, DocumentRepositoryError, 
    TelemetryDocument, TelemetryDocumentRepository
};
use super::model::MongoTelemetryRecord;

pub struct MongoTelemetryRepository {
    collection: Collection<MongoTelemetryRecord>,
}

impl MongoTelemetryRepository {
    pub const COLLECTION_NAME: &'static str = "telemetry_records";

    pub fn new(database: &Database) -> Self {
        let collection = database.collection::<MongoTelemetryRecord>(Self::COLLECTION_NAME);
        Self { collection }
    }

    /// Initialize mandatory compound indexes for high-throughput query performance
    pub async fn initialize_indexes(&self) -> Result<(), DocumentRepositoryError> {
        // Compound index on (device_id ASC, timestamp DESC) for rapid time-series range scans
        let device_time_index = IndexModel::builder()
            .keys(doc! {
                "device_id": 1,
                "timestamp": -1
            })
            .options(
                IndexOptions::builder()
                    .name(Some("idx_device_time".to_string()))
                    .background(Some(true))
                    .build()
            )
            .build();

        // Multikey index on tags for categorical filtering
        let tags_index = IndexModel::builder()
            .keys(doc! { "tags": 1 })
            .options(
                IndexOptions::builder()
                    .name(Some("idx_tags".to_string()))
                    .background(Some(true))
                    .build()
            )
            .build();

        self.collection
            .create_indexes(vec![device_time_index, tags_index], None)
            .await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Index creation failed: {e}")))?;

        tracing::info!("MongoDB telemetry collection indexes verified successfully");
        Ok(())
    }
}
```

### Implementing CRUD and Query Trait Methods

```rust
#[async_trait]
impl TelemetryDocumentRepository for MongoTelemetryRepository {
    async fn insert(&self, doc: &TelemetryDocument) -> Result<(), DocumentRepositoryError> {
        let record = MongoTelemetryRecord::from_domain(doc)
            .map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))?;

        match self.collection.insert_one(&record, None).await {
            Ok(_) => Ok(()),
            Err(e) => {
                if let mongodb::error::ErrorKind::Command(ref cmd_err) = *e.kind {
                    if cmd_err.code == 11000 {
                        return Err(DocumentRepositoryError::DuplicateKey(doc.id.0.to_string()));
                    }
                }
                Err(DocumentRepositoryError::Storage(anyhow::anyhow!("Failed to insert document: {e}")))
            }
        }
    }

    async fn insert_batch(&self, docs: &[TelemetryDocument]) -> Result<usize, DocumentRepositoryError> {
        if docs.is_empty() {
            return Ok(0);
        }

        let records: Result<Vec<_>, _> = docs.iter()
            .map(MongoTelemetryRecord::from_domain)
            .collect();
        let records = records.map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))?;

        // Disable ordered inserts so that one failed document does not abort the remaining inserts
        let options = InsertManyOptions::builder()
            .ordered(false)
            .build();

        let result = self.collection.insert_many(records, options).await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Batch insert failed: {e}")))?;

        Ok(result.inserted_ids.len())
    }

    async fn find_by_id(&self, id: DocumentId) -> Result<Option<TelemetryDocument>, DocumentRepositoryError> {
        let filter = doc! { "_id": id.0.to_string() };

        let record_opt = self.collection.find_one(filter, None).await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Query execution failed: {e}")))?;

        match record_opt {
            Some(record) => {
                let domain = record.into_domain()
                    .map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))?;
                Ok(Some(domain))
            }
            None => Ok(None),
        }
    }

    async fn update_with_occ(&self, doc: &TelemetryDocument) -> Result<(), DocumentRepositoryError> {
        let current_version = doc.version;
        let next_version = current_version + 1;
        let serialized_payload = mongodb::bson::to_document(&doc.payload.fields)
            .map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))?;

        // Atomic check-and-set query filter
        let filter = doc! {
            "_id": doc.id.0.to_string(),
            "version": current_version as i64
        };

        let update = doc! {
            "$set": {
                "payload": serialized_payload,
                "tags": &doc.tags,
                "version": next_version as i64,
            }
        };

        let result = self.collection.update_one(filter, update, None).await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Update failed: {e}")))?;

        if result.matched_count == 0 {
            // Check whether the document is missing entirely or version mismatched
            let exists = self.find_by_id(doc.id).await?.is_some();
            if exists {
                return Err(DocumentRepositoryError::ConcurrencyConflict(doc.id, current_version));
            } else {
                return Err(DocumentRepositoryError::NotFound(doc.id));
            }
        }

        Ok(())
    }

    async fn stream_by_device(
        &self, 
        device_id: DeviceId, 
        start: DateTime<Utc>, 
        end: DateTime<Utc>
    ) -> Result<Box<dyn futures_util::Stream<Item = Result<TelemetryDocument, DocumentRepositoryError>> + Send + Unpin>, DocumentRepositoryError> {
        let start_bson = mongodb::bson::DateTime::from_millis(start.timestamp_millis());
        let end_bson = mongodb::bson::DateTime::from_millis(end.timestamp_millis());

        let filter = doc! {
            "device_id": device_id.0.to_string(),
            "timestamp": {
                "$gte": start_bson,
                "$lte": end_bson
            }
        };

        // Enforce ascending chronological order utilizing our compound index
        let options = FindOptions::builder()
            .sort(doc! { "timestamp": 1 })
            .batch_size(1000) // Optimal chunking for network transport
            .build();

        let cursor = self.collection.find(filter, options).await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Cursor initialization failed: {e}")))?;

        // Map the driver's asynchronous cursor into a stream of clean domain entities
        let mapped_stream = cursor.map(|res| {
            res.map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Stream read error: {e}")))
                .and_then(|record| {
                    record.into_domain()
                        .map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))
                })
        });

        Ok(Box::new(Box::pin(mapped_stream)))
    }
}
```

### Memory-Efficient Streaming Mechanics

In scripting environments like Python, executing a database find operation frequently defaults to loading an entire query result set into memory (`cursor.fetchall()`), leading to severe memory bloat and out-of-memory (OOM) failures under production data volumes.

In contrast, our Rust implementation relies on `mongodb::Cursor` implementing `futures_util::Stream`. When invoking `stream_by_device`:

1. The driver establishes an open cursor on the server and fetches an initial batch of 1,000 documents over TCP.
2. The calling application consumes items one by one using `.next().await` or `.try_next().await`.
3. When the local buffer drains, the cursor automatically dispatches an asynchronous `getMore` command across the network to request the subsequent batch.
4. Total resident memory in the Rust microservice remains fixed and proportional only to the `batch_size` (e.g., 1,000 documents), regardless of whether the query scans 5,000 or 50,000,000 telemetry events.

## 5. Optimistic Concurrency Control, Idempotency, and Failure Recovery

Distributed telemetry environments cannot rely on distributed locking or multi-document write transactions across disconnected database systems. When multiple asynchronous workers, edge collectors, or API instances update shared telemetry state concurrently, systems prevent lost updates through **Optimistic Concurrency Control (OCC)**.

### Version-Based Check-and-Set Invariants

Under OCC, every stored document includes an integer `version` field. When a client reads a document, it receives the current version N. When issuing a mutation, the query conditionally updates the record _only if_ the database version is still N, atomically incrementing it to N + 1:

```
Worker 1 (Reads v1) -------------------------> Updates (v1 -> v2) [SUCCEEDS]
                                                   |
Worker 2 (Reads v1) -------- (Attempts Update) ---+-> Version is now v2!
                                                      Update fails matched_count == 0
                                                      Throws ConcurrencyConflict!
```

This guarantees safety without lock contention:

- If the update affects 1 document (`matched_count == 1`), the atomic compare-and-swap succeeded.
- If the update affects 0 documents (`matched_count == 0`), an interleaved write modified the document first. The repository catches this condition and returns `DocumentRepositoryError::ConcurrencyConflict(id, version)`, allowing the caller to reload, reconcile, or retry.

### Error Classification and Retries

The MongoDB driver differentiates between transient network glitches and fatal semantic errors. Production systems classify these errors systematically:

```rust
// crates/infra/src/mongo/resilience.rs

use std::time::Duration;
use tokio::time::sleep;

/// Determine whether a database error warrants a transient retry
pub fn is_transient_error(err: &mongodb::error::Error) -> bool {
    use mongodb::error::ErrorKind;

    match *err.kind {
        // Network timeouts, dropped sockets, and server election failovers are transient
        ErrorKind::Io(_) => true,
        ErrorKind::ServerSelection { .. } => true,
        ErrorKind::Command(ref cmd) => {
            // MongoDB error codes for transient network/master failover
            // 11600 = InterruptedAtShutdown, 10107 = NotWritablePrimary, 13435 = NotPrimary
            matches!(cmd.code, 11600 | 10107 | 13435 | 91)
        }
        _ => false,
    }
}

/// Execute a database operation with exponential backoff for transient failures
pub async fn with_retry<F, Fut, T>(mut op: F, max_attempts: usize) -> Result<T, mongodb::error::Error>
where
    F: FnMut() -> Fut,
    Fut: std::future::Future<Output = Result<T, mongodb::error::Error>>,
{
    let mut attempt = 0;
    let mut backoff = Duration::from_millis(100);

    loop {
        attempt += 1;
        match op().await {
            Ok(val) => return Ok(val),
            Err(err) if is_transient_error(&err) && attempt < max_attempts => {
                tracing::warn!(
                    attempt,
                    max_attempts,
                    error = %err,
                    backoff_ms = backoff.as_millis(),
                    "Transient database error encountered. Retrying operation..."
                );
                sleep(backoff).await;
                backoff *= 2; // Exponential backoff
            }
            Err(fatal) => return Err(fatal),
        }
    }
}
```

## 6. Analytical Aggregation Pipelines in Native BSON

While simple telemetry retrieval uses standard index-backed queries, operational dashboards and anomaly detection require multi-stage analytical transformations executed directly on the database cluster. MongoDB's Aggregation Framework provides a composable data processing pipeline that processes documents in stages.

### Aggregation Pipeline Architecture

Consider an operational requirement to calculate rolling telemetry statistics for a specific device:

1. `$match`: Filter records for a given `device_id` within a 24-hour time window.
2. `$project`: Extract sensor metrics from the dynamic payload and calculate error indicators.
3. `$group`: Bucket metrics by hour, calculating average values, maximum readings, and total anomaly counts.
4. `$sort`: Order the time-bucketed aggregates chronologically.

```
       +-------------------------------------------------------+
       | Stage 1: $match                                       |
       | Filter by device_id and timestamp window              |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       | Stage 2: $project                                     |
       | Extract dynamic temperature and pressure fields       |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       | Stage 3: $group                                       |
       | Group by hour: calculate avg(temp), max(pressure)     |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       | Stage 4: $sort                                        |
       | Order chronologically (timestamp: 1)                  |
       +-------------------------------------------------------+
```

### Implementing Type-Safe Pipelines in Rust

We construct the pipeline using the `doc!` and `bson!` macros and deserialize the pipeline results directly into a typed analytical model:

```rust
// crates/infra/src/mongo/analytics.rs

use chrono::{DateTime, Utc};
use futures_util::stream::TryStreamExt;
use mongodb::bson::{doc, Document};
use mongodb::Collection;
use serde::{Deserialize, Serialize};

use crate::domain::telemetry::{DeviceId, DocumentRepositoryError};
use super::model::MongoTelemetryRecord;

/// Typed projection of aggregated operational telemetry metrics
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct HourlyTelemetrySummary {
    #[serde(rename = "_id")]
    pub hour_bucket: String,
    pub sample_count: u64,
    pub avg_temperature: Option<f64>,
    pub max_pressure: Option<f64>,
    pub error_tag_count: u64,
}

pub struct TelemetryAnalyticsService {
    collection: Collection<MongoTelemetryRecord>,
}

impl TelemetryAnalyticsService {
    pub fn new(collection: Collection<MongoTelemetryRecord>) -> Self {
        Self { collection }
    }

    pub async fn compute_hourly_summary(
        &self,
        device_id: DeviceId,
        start: DateTime<Utc>,
        end: DateTime<Utc>,
    ) -> Result<Vec<HourlyTelemetrySummary>, DocumentRepositoryError> {
        let start_bson = mongodb::bson::DateTime::from_millis(start.timestamp_millis());
        let end_bson = mongodb::bson::DateTime::from_millis(end.timestamp_millis());

        // Construct multi-stage aggregation pipeline
        let pipeline = vec![
            // Stage 1: Match device and time window (uses idx_device_time index)
            doc! {
                "$match": {
                    "device_id": device_id.0.to_string(),
                    "timestamp": {
                        "$gte": start_bson,
                        "$lte": end_bson
                    }
                }
            },
            // Stage 2: Project normalized metrics from dynamic payload
            doc! {
                "$project": {
                    "timestamp": 1,
                    "temperature": "$payload.temperature",
                    "pressure": "$payload.pressure",
                    "has_error": {
                        "$cond": [
                            { "$in": ["error", "$tags"] },
                            1,
                            0
                        ]
                    }
                }
            },
            // Stage 3: Group by ISO date-hour string
            doc! {
                "$group": {
                    "_id": {
                        "$dateToString": {
                            "format": "%Y-%m-%d %H:00:00",
                            "date": "$timestamp"
                        }
                    },
                    "sample_count": { "$sum": 1 },
                    "avg_temperature": { "$avg": "$temperature" },
                    "max_pressure": { "$max": "$pressure" },
                    "error_tag_count": { "$sum": "$has_error" }
                }
            },
            // Stage 4: Chronological sort
            doc! {
                "$sort": { "_id": 1 }
            },
        ];

        let mut cursor = self.collection
            .aggregate(pipeline, None)
            .await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Aggregation failed: {e}")))?;

        let mut results = Vec::new();
        while let Some(doc) = cursor.try_next().await
            .map_err(|e| DocumentRepositoryError::Storage(anyhow::anyhow!("Cursor iteration error: {e}")))? 
        {
            let summary: HourlyTelemetrySummary = mongodb::bson::from_document(doc)
                .map_err(|e| DocumentRepositoryError::Serialization(e.to_string()))?;
            results.push(summary);
        }

        Ok(results)
    }
}
```

## 7. Production Verification: Ephemeral Integration Testing and Testcontainers

Unit tests with mocked traits verify logic in isolation, but only integration testing against a real database instance validates index coverage, BSON serialization accuracy, and concurrency semantics.

We use **Testcontainers** to spin up an ephemeral, isolated MongoDB container during the test suite execution. This guarantees deterministic, isolated test environments without requiring pre-configured external infrastructure.

### Ephemeral Container Test Suite

```rust
// crates/infra/tests/mongo_integration_test.rs

#[cfg(test)]
mod tests {
    use chrono::Utc;
    use std::collections::HashMap;
    use testcontainers::runners::AsyncRunner;
    use testcontainers_modules::mongo::Mongo;
    use uuid::Uuid;

    use domain::telemetry::{
        DeviceId, DocumentId, DocumentRepositoryError, 
        DynamicPayload, TelemetryDocument, TelemetryDocumentRepository
    };
    use infra::mongo::client::{create_mongo_client, MongoConfig};
    use infra::mongo::repository::MongoTelemetryRepository;

    #[tokio::test]
    async fn test_mongo_persistence_lifecycle_and_occ() {
        // 1. Launch isolated MongoDB container
        let node = Mongo::default().start().await.expect("Failed to start Mongo container");
        let port = node.get_host_port_ipv4(27017).await.expect("Failed to get port");

        let config = MongoConfig {
            connection_uri: format!("mongodb://127.0.0.1:{port}"),
            database_name: "test_telemetry".to_string(),
            ..Default::default()
        };

        // 2. Initialize driver client and database
        let client = create_mongo_client(&config).await.expect("Client creation failed");
        let db = client.database(&config.database_name);
        let repo = MongoTelemetryRepository::new(&db);

        // Verify index initialization
        repo.initialize_indexes().await.expect("Indexing failed");

        // 3. Construct and insert test domain document
        let doc_id = DocumentId::new();
        let dev_id = DeviceId(Uuid::new_v4());
        let mut fields = HashMap::new();
        fields.insert("voltage".to_string(), serde_json::json!(230.5));
        fields.insert("firmware".to_string(), serde_json::json!("v2.1.0"));

        let doc = TelemetryDocument {
            id: doc_id,
            device_id: dev_id,
            timestamp: Utc::now(),
            schema_version: 1,
            payload: DynamicPayload { fields },
            tags: vec!["production".to_string(), "gateway".to_string()],
            version: 1,
        };

        repo.insert(&doc).await.expect("Insertion failed");

        // 4. Verify duplicate key rejection
        let duplicate_result = repo.insert(&doc).await;
        assert!(matches!(duplicate_result, Err(DocumentRepositoryError::DuplicateKey(_))));

        // 5. Retrieve by DocumentId and assert exact field equality
        let fetched = repo.find_by_id(doc_id).await
            .expect("Find failed")
            .expect("Document should exist");

        assert_eq!(fetched.id, doc_id);
        assert_eq!(fetched.device_id, dev_id);
        assert_eq!(fetched.version, 1);
        assert_eq!(
            fetched.payload.fields.get("voltage").unwrap(), 
            &serde_json::json!(230.5)
        );

        // 6. Test Optimistic Concurrency Control (OCC)
        let mut updated_doc = fetched.clone();
        updated_doc.payload.fields.insert("voltage".to_string(), serde_json::json!(231.2));
        
        // Successful update with current version = 1 (will increment to 2)
        repo.update_with_occ(&updated_doc).await.expect("OCC update should succeed");

        // Attempting an update with the old version (version 1) must fail with ConcurrencyConflict
        let stale_update_result = repo.update_with_occ(&fetched).await;
        assert!(matches!(
            stale_update_result,
            Err(DocumentRepositoryError::ConcurrencyConflict(id, 1)) if id == doc_id
        ));

        // 7. Test Streaming Range Query
        use futures_util::StreamExt;
        let start = Utc::now() - chrono::Duration::hours(1);
        let end = Utc::now() + chrono::Duration::hours(1);

        let mut stream = repo.stream_by_device(dev_id, start, end).await
            .expect("Stream creation failed");

        let mut streamed_count = 0;
        while let Some(item) = stream.next().await {
            let record = item.expect("Stream record read failed");
            assert_eq!(record.device_id, dev_id);
            streamed_count += 1;
        }

        assert_eq!(streamed_count, 1);
    }
}
```

## 8. Summary of Architectural Achievements

By establishing document persistence alongside our relational data layer, our systems platform achieves:

1. **Polyglot Clean Architecture**: Relational identity invariants and semi-structured telemetry payloads coexist cleanly behind decoupled domain ports, isolating core business logic from database drivers.
2. **Asynchronous Connection Topology**: The official `mongodb` crate integrates natively with Tokio, managing pooled TCP connections, topology discovery, and read/write durability concerns without blocking runtime threads.
3. **Type-Safe BSON Modeling**: Robust Serde mappings bridge domain UUIDs, UTC date precision, and polymorphic JSON payloads with native BSON representations.
4. **Memory-Conscious Stream Processing**: Cursors stream million-document query results lazily in fixed-size batches, eliminating out-of-memory vulnerabilities.
5. **Lock-Free Concurrency Safety**: Optimistic Concurrency Control guarantees data integrity and prevents lost updates across distributed ingestion workers.
6. **In-Engine Analytics**: Composable aggregation pipelines calculate complex operational summaries within the database engine, returning typed domain structures.
7. **Deterministic Verification**: Automated ephemeral integration tests validate drivers, queries, indexes, and concurrency controls under real-world database conditions.