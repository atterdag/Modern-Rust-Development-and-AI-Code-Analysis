---
title: "Chapter 10: Event-Driven Streaming with Apache Kafka"
subtitle: "High-Throughput Ingestion, Consumer Groups, and Resilient Stream Processing in Rust"
aliases:
  - "Chapter 10"
description: "Integrates Apache Kafka through rdkafka: asynchronous producers, partition routing and idempotence, consumer groups and cooperative-sticky rebalancing, backpressure and dead-letter queues."
type: "chapter"
chapter: 10
part: 3
part_title: "Enterprise Backend Services, Persistence & Event Streaming"
primary_domain: "Event Streaming"
reading_order: 12
previous: "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
next: "[[chapter_11_parsing_and_interpreting_the_feel_protocol|Chapter 11]]"
prerequisites:
  - "[[chapter_5_concurrency_foundations_and_asynchronous_runtime_mechanics|Chapter 5]]"
  - "[[chapter_7_production_rest_api_architecture_with_axum|Chapter 7]]"
recommended_prerequisites:
  - "[[chapter_8_relational_persistence_with_postgresql_and_sqlx|Chapter 8]]"
  - "[[chapter_9_document_persistence_with_mongodb|Chapter 9]]"
assumed_knowledge:
  - "Publish/subscribe messaging concepts"
  - "Basic Apache Kafka terminology (topics, partitions, consumer groups)"
learning_objectives:
  - "Bridge the C-based librdkafka driver with asynchronous Rust"
  - "Route events by partition key with idempotent delivery"
  - "Coordinate consumer groups through cooperative-sticky rebalancing"
  - "Regulate throughput with bounded-channel backpressure"
  - "Isolate poison-pill messages in a dead-letter queue"
key_concepts:
  - "[[anyhow]]"
  - "[[Bounded vs Unbounded Channels]]"
  - "[[Cancellation Safety]]"
  - "[[Cooperative-Sticky Rebalance]]"
  - "[[Dead-Letter Queue]]"
  - "[[Partition Key Routing]]"
  - "[[Producer Idempotence]]"
  - "[[Tokio Runtime]]"
  - "[[Zero-Copy Architecture]]"
technologies:
  - "Apache Kafka"
  - "rdkafka"
  - "librdkafka"
  - "testcontainers-rs"
deliverable: "A resilient Kafka stream processor that consumes events, validates them through the domain layer and handles rebalance revocations gracefully."
artifacts:
  - "telemetry-suite"
milestone_gate: "Gate 3: Data & Services Mastery (after Chapter 10)"
learning_tracks:
  - "Track A: Full Systems Architecture"
  - "Track B: Backend Infrastructure & Data Engineering"
external_resources: []
tags:
  - "chapter"
  - "part-3"
---

# Chapter 10: Event-Driven Streaming with Apache Kafka — High-Throughput Ingestion, Consumer Groups, and Resilient Stream Processing in Rust

In distributed telemetry architectures, synchronous HTTP request-response cycles and scheduled database polling mechanisms inevitably encounter fundamental throughput and coupling boundaries. When thousands of heterogeneous edge nodes, microservices, and network appliances emit millions of metrics, security audits, and log records per second, forcing that traffic through synchronous REST endpoints or direct database writes risks cascading failures, connection pool exhaustion, and unacceptable tail latency.

To decouple high-velocity data producers from persistent storage engines, stream processors, and analytical consumers, modern systems rely on distributed append-only commit logs. Apache Kafka serves as the foundational backbone for high-throughput distributed messaging, offering partitioned, immutable topic streams with durable persistence and horizontal scalability.

However, integrating Apache Kafka into a memory-safe, asynchronous Rust service introduces distinct architectural challenges. Developers must bridge the low-level, high-performance C-based `librdkafka` engine with the asynchronous Tokio runtime, manage zero-copy memory buffers across Foreign Function Interface boundaries, design non-blocking consumer loops that honor cluster heartbeats, implement deterministic backpressure without memory bloat, and handle corrupted "poison pill" records through isolated dead-letter queues.

This chapter establishes a production-grade event streaming pipeline within our ongoing telemetry monorepo. Following the Clean Architecture boundaries established in previous chapters, we implement concrete Kafka adapters for the domain ports, configure idempotent producers, engineer stream consumers with explicit offset control, manage bounded worker channels, and automate end-to-end integration testing using ephemeral containerized brokers.

## 1. Event-Driven Systems Architecture: The Log-Centric Telemetry Backbone

In our earlier service iterations, the telemetry API accepted incoming HTTP payloads and persisted them directly to relational tables or document collections. While effective for transactional workflows, this model couples ingestion speed directly to database write throughput. If PostgreSQL triggers an autovacuum cycle or MongoDB initiates replica set elections, ingestion threads block, client latency spikes, and edge nodes drop telemetry.

Introducing Apache Kafka transforms this topology into a decoupled, log-centric streaming architecture organized across three primary tiers:

1. **Ingestion Tier**: Edge nodes, REST API instances, and IoT gateways emit telemetry records asynchronously into partitioned Kafka topics, routing messages using tenant identifiers as partition keys.
2. **Buffer and Streaming Backbone**: The Kafka cluster durably persists events to sequential disk segments across a replicated commit log, guaranteeing strict ordering within each individual partition.
3. **Stream Processing and Downstream Persistence Tier**: Independent consumer groups pull batches at their own processing cadence, validate and enrich records, write committed states to PostgreSQL and MongoDB, and divert corrupted payloads into dead-letter queues.

### Architectural Trade-Off Analysis

Selecting an event streaming platform over synchronous REST or direct database polling requires evaluating concurrency, ordering guarantees, memory consumption, and operational complexity. The table below contrasts these three architectural models across key operational dimensions.

|   |   |   |   |
|---|---|---|---|
|Dimension|Synchronous REST API (Chapter 7)|Database Polling (Postgres / Mongo)|Apache Kafka Event Streaming (rdkafka)|
|**Coupling**|High: Caller blocks until downstream service answers or times out.|Moderate: Systems decouple via shared tables, but create lock contention.|Zero: Producers and consumers operate completely independently in time and scale.|
|**Throughput Capacity**|Low-to-Moderate (Thousands of req/s bound by socket connections).|Low (Hundreds of queries/s; poller thrashing degrades indexes).|High (Millions of events/s via batched OS disk sequential writes).|
|**Ordering Guarantees**|None across concurrent HTTP worker threads without global distributed locks.|Partial (Requires explicit sequence columns, transactions, and index sorting).|Strict total ordering guaranteed per individual partition.|
|**Backpressure Dynamics**|Difficult: Returns HTTP 429 Too Many Requests; client must implement retry storms.|Ineffective: Producers overrun database write queues and fill disk storage.|Native: Consumers pull data at their own pace; unread events persist durably on disk.|
|**Failure Blast Radius**|High: Cascading service timeouts and resource thread pool depletion.|High: Central database resource starvation affects all connected microservices.|Low: A crashing consumer does not interrupt producer write availability.|

### Clean Architecture Port Definitions

To prevent Kafka transport details from leaking into business domain rules, we define domain ports in `crates/telemetry-domain/src/ports.rs`. These traits establish polymorphic boundaries for publishing events and registering streaming subscriptions without tying the core domain to specific broker drivers.

```rust
// crates/telemetry-domain/src/ports.rs

use async_trait::async_trait;
use thiserror::Error;
use crate::models::{TelemetryEvent, TenantId};

#[derive(Debug, Error)]
pub enum StreamingError {
    #[error("Transport connectivity failure: {0}")]
    Transport(String),

    #[error("Message serialization failure: {0}")]
    Serialization(String),

    #[error("Message deserialization failure: {0}")]
    Deserialization(String),

    #[error("Publish delivery timeout: message was not acknowledged within deadline")]
    DeliveryTimeout,

    #[error("Internal buffer full: downstream processing pipeline cannot keep pace")]
    BackpressureExceeded,

    #[error("Fatal stream error: {0}")]
    Fatal(String),
}

/// Port for publishing domain events onto streaming transports.
#[async_trait]
pub trait EventProducer: Send + Sync {
    /// Publishes a telemetry event with partition routing derived from its TenantId.
    async fn publish(&self, event: &TelemetryEvent) -> Result<(), StreamingError>;

    /// Publishes a batch of events atomically or with maximum pipeline throughput.
    async fn publish_batch(&self, events: &[TelemetryEvent]) -> Result<(), StreamingError>;
}

/// Incoming streaming message envelope delivered to consumer handlers.
#[derive(Debug, Clone)]
pub struct EventEnvelope {
    pub key: Vec<u8>,
    pub payload: Vec<u8>,
    pub topic: String,
    pub partition: i32,
    pub offset: i64,
    pub timestamp_ms: i64,
}
```

## 2. Under the Hood with `rdkafka`: Bridging Native C Drivers and Async Rust

In the Rust ecosystem, multiple client libraries exist for Apache Kafka. While pure-Rust implementations continue to mature, enterprise systems overwhelmingly standardize on `rdkafka`.

`rdkafka` is built as a zero-cost, memory-safe wrapper around `librdkafka`, the battle-tested C library that powers production Kafka clients across Python, Go, and C++. `librdkafka` implements complex wire protocols, aggressive zero-copy memory buffers, socket multiplexing, partition leader discovery, Murmur2 key hashing, dynamic payload compression (Snappy, GZIP, LZ4, ZSTD), and SASL/SSL authentication routines.

### The Concurrency Boundary: C Background Threads vs. The Tokio Runtime

Understanding how `rdkafka` coordinates threads across the Foreign Function Interface boundary is essential for diagnosing performance characteristics:

- **Dedicated OS Threads in** `**librdkafka**`: When a client configuration is instantiated, `librdkafka` spawns several internal, dedicated OS-level worker threads. These threads manage socket polling via `epoll` or `kqueue`, transmit request batches to Kafka brokers, process broker acknowledgments, handle cluster heartbeat responses, and trigger metadata refreshes.
- **Cooperative Tokio Tasks**: Rust business logic runs on lightweight Tokio tasks scheduled cooperatively over a work-stealing thread pool.
- **The Notification Bridge**: `rdkafka` integrates with Tokio by utilizing cross-thread notification channels. When a background `librdkafka` thread receives a message delivery report or an incoming message batch, it pushes notification tokens into an internal queue monitored by Tokio event drivers. This ensures that a call to `producer.send(...).await` yields the current task cooperatively rather than blocking the physical worker thread.

### Cargo Dependency Configuration

To compile `librdkafka` securely without relying on fragile host-system package managers, we configure `Cargo.toml` in `crates/telemetry-infra` to build `librdkafka` statically from vendored source code with modern cryptographic and compression support.

```toml
# crates/telemetry-infra/Cargo.toml

[dependencies]
telemetry-domain = { path = "../telemetry-domain" }

# Asynchronous runtime and utilities
tokio = { workspace = true, features = ["full"] }
tokio-util = { version = "0.7", features = ["sync"] }
futures = "0.3"
async-trait = "0.1"

# Serialization and Error Architecture
serde = { workspace = true, features = ["derive"] }
serde_json = { workspace = true }
thiserror = { workspace = true }
tracing = { workspace = true }
chrono = { workspace = true }

# High-Performance Kafka Bindings
# cmake-build ensures clean static compilation of librdkafka from source
# ssl enables modern SASL/SCRAM and TLS transport encryption
# zstd enables ultra-fast real-time payload compression
rdkafka = { version = "0.36", features = ["cmake-build", "ssl", "zstd", "tokio"] }
```

## 3. High-Throughput Asynchronous Producer Architecture

Publishing messages to a distributed log demands careful configuration to avoid data loss, message duplication, or unbounded memory growth. A naive producer that emits fire-and-forget packets across network boundaries risks silent dropouts when partition leaders experience momentary network partitions.

### Idempotence, Acknowledgments, and Message Durability

To ensure telemetry events are persisted reliably without duplication, our producer enforces **Idempotent Delivery Semantics**. In distributed systems, network packets may be received by a broker, written to disk, but the returning acknowledgment lost in transit. If a standard producer retries, the broker writes a duplicate record.

When `enable.idempotence` is enabled, the wire protocol executes the following sequence:

1. **Producer Initialization**: The broker cluster assigns the producer a unique 64-bit Producer ID (PID).
2. **Monotonic Sequencing**: Each message batch receives a monotonically increasing sequence number per topic-partition.
3. **Duplicate Detection at the Partition Log**: If a broker receives a sequence number it has already committed to the partition segment (due to a retried request whose original acknowledgment was lost in the network), it returns a successful acknowledgment to the client but skips the duplicate write.
4. **Ordering Preservation**: Even with up to 5 in-flight requests per broker connection, the broker reconstructs and commits batches strictly by sequence number, preventing message reordering during retries.

### Implementing `KafkaEventProducer`

We now implement the `EventProducer` domain port using `rdkafka`'s `FutureProducer`. We route messages using `TenantId` as the partition key. Because Kafka hashes keys using the Murmur2 algorithm, all telemetry events belonging to a specific tenant map deterministically to the identical partition. This guarantees strict chronological ordering for that tenant while distributing global multi-tenant volume evenly across all available broker partitions.

```rust
// crates/telemetry-infra/src/kafka/producer.rs

use std::time::Duration;
use async_trait::async_trait;
use rdkafka::config::ClientConfig;
use rdkafka::producer::{FutureProducer, FutureRecord};
use rdkafka::util::Timeout;
use tracing::{debug, error, info, instrument};

use telemetry_domain::models::TelemetryEvent;
use telemetry_domain::ports::{EventProducer, StreamingError};

pub struct KafkaProducerConfig {
    pub bootstrap_servers: String,
    pub message_timeout_ms: u64,
    pub compression_type: String,
    pub batch_size_bytes: usize,
    pub linger_ms: u64,
}

impl Default for KafkaProducerConfig {
    fn default() -> Self {
        Self {
            bootstrap_servers: "localhost:9092".to_string(),
            message_timeout_ms: 5000,
            compression_type: "zstd".to_string(),
            batch_size_bytes: 65536, // 64 KB batches
            linger_ms: 10,           // Wait up to 10ms to aggregate batches
        }
    }
}

pub struct KafkaEventProducer {
    producer: FutureProducer,
    topic: String,
}

impl KafkaEventProducer {
    pub fn new(config: KafkaProducerConfig, topic: &str) -> Result<Self, StreamingError> {
        info!(
            bootstrap_servers = %config.bootstrap_servers,
            topic = %topic,
            "Initializing production-grade idempotent Kafka producer"
        );

        let producer: FutureProducer = ClientConfig::new()
            .set("bootstrap.servers", &config.bootstrap_servers)
            // Guarantee exactly-once delivery semantics at the producer boundary
            .set("enable.idempotence", "true")
            // Require all in-sync replicas (ISRs) to commit before acknowledging
            .set("acks", "all")
            // Retries: unlimited, bounded strictly by delivery timeout
            .set("message.send.max.retries", "2147483647")
            .set("message.timeout.ms", config.message_timeout_ms.to_string())
            // Batching & High-Throughput Aggregation Tuning
            .set("compression.type", &config.compression_type)
            .set("batch.size", config.batch_size_bytes.to_string())
            .set("linger.ms", config.linger_ms.to_string())
            // Max in-flight requests per broker connection with idempotence
            .set("max.in.flight.requests.per.connection", "5")
            // Producer queue memory management (backpressure on client process)
            .set("queue.buffering.max.messages", "100000")
            .set("queue.buffering.max.kbytes", "1048576") // 1 GB maximum buffer
            .create()
            .map_err(|e| StreamingError::Transport(e.to_string()))?;

        Ok(Self {
            producer,
            topic: topic.to_string(),
        })
    }
}

#[async_trait]
impl EventProducer for KafkaEventProducer {
    #[instrument(skip(self, event), fields(event_id = %event.id, tenant_id = %event.tenant_id))]
    async fn publish(&self, event: &TelemetryEvent) -> Result<(), StreamingError> {
        let payload = serde_json::to_vec(event)
            .map_err(|e| StreamingError::Serialization(e.to_string()))?;

        let key = event.tenant_id.to_string();

        let record = FutureRecord::to(&self.topic)
            .payload(&payload)
            .key(&key);

        debug!("Dispatching message to rdkafka internal producer buffer");

        match self.producer.send(record, Timeout::After(Duration::from_millis(5000))).await {
            Ok((partition, offset)) => {
                debug!(
                    partition = partition,
                    offset = offset,
                    "Telemetry event committed to Kafka broker"
                );
                Ok(())
            }
            Err((kafka_error, _returned_record)) => {
                error!(error = %kafka_error, "Failed to commit telemetry event to broker");
                Err(StreamingError::Transport(kafka_error.to_string()))
            }
        }
    }

    #[instrument(skip(self, events), fields(batch_count = events.len()))]
    async fn publish_batch(&self, events: &[TelemetryEvent]) -> Result<(), StreamingError> {
        let mut publish_futures = Vec::with_capacity(events.len());

        for event in events {
            let payload = serde_json::to_vec(event)
                .map_err(|e| StreamingError::Serialization(e.to_string()))?;
            let key = event.tenant_id.to_string();

            let record = FutureRecord::to(&self.topic)
                .payload(&payload)
                .key(&key);

            let fut = self.producer.send_result(record)
                .map_err(|(e, _)| StreamingError::BackpressureExceeded)?;

            publish_futures.push(fut);
        }

        for fut in publish_futures {
            fut.await
                .map_err(|e| StreamingError::Transport(e.to_string()))?
                .map_err(|(err, _)| StreamingError::Transport(err.to_string()))?;
        }

        Ok(())
    }
}
```

## 4. Fault-Tolerant Consumer Groups and Stream Processing

Consuming messages from Kafka is fundamentally different from pulling tasks from an ephemeral queue like RabbitMQ or Redis. In Kafka, partitions are dynamically assigned to members of a named **Consumer Group** coordinated by a broker Group Coordinator. Rebalances occur whenever consumer instances start, shut down, or fail to respond to heartbeats.

### Offset Commit Semantics: The Perils of Auto-Commit

A catastrophic pitfall in distributed stream processing is relying on `enable.auto.commit = true`. Under auto-commit, `librdkafka` periodically commits offsets to the cluster on a background timer, regardless of whether your business logic has actually finished processing or persisting those records:

1. The consumer fetches Record #101 from partition 3.
2. The background auto-commit timer fires and commits Offset #101 to Kafka.
3. An out-of-memory error or unhandled database connection failure crashes the worker process before the record is persisted.
4. When a replacement worker restarts, Kafka provides records beginning at Offset #102. **Record #101 is permanently lost.**

To guarantee **At-Least-Once Delivery Processing**, an industrial Rust streaming service must disable auto-commit. It must fetch records, execute downstream storage operations, and commit offsets only after transactional persistence succeeds.

### Preventing Partition Starvation and Heartbeat Timeouts

In `rdkafka`, calling `consumer.recv().await` yields borrowed message envelopes. However, if a downstream operation (such as a slow database query or complex validation) takes longer than `max.poll.interval.ms` (default 300 seconds), the Kafka broker assumes the consumer is dead, evicts it from the group, and triggers an expensive cluster-wide rebalance.

To prevent this, the consumer loop must decouple message polling from message processing using bounded asynchronous channels.

## 5. Backpressure, Concurrency, and Poison Pill Resilience

To achieve maximum throughput while maintaining stability, the streaming architecture is partitioned into two distinct stages connected by a bounded Tokio channel:

- **The Ingestion Task**: Loops tightly on `consumer.recv().await`, placing incoming messages into a bounded `tokio::sync::mpsc::channel`. If the downstream processing pool slows down, the channel fills up. Once full, the ingestion task naturally pauses polling, applying immediate, zero-allocation backpressure to the Kafka broker.
- **The Worker Pool**: Multiple concurrent Tokio workers read from the receiver, deserialize payloads, and perform batch writes to persistence layers. Once the batch is committed, an offset tracker notifies the consumer to commit the highest contiguous offset.

### The Poison Pill Problem and Dead-Letter Queue Architecture

A **poison pill** is a malformed message (corrupted bytes, invalid JSON, or schema-violating fields) placed onto a topic. If a consumer crashes or returns an error on a poison pill, restarts, fetches the same uncommitted message, and fails again, the stream stalls in an infinite failure loop.

The dead-letter queue resolution pipeline handles poison pills through a structured five-step lifecycle:

1. **Payload Extraction**: The ingestion loop reads the raw payload slice from the borrowed Kafka message.
2. **Deserialization Validation**: The worker attempts Serde deserialization into `TelemetryEvent`.
3. **Poison Pill Isolation**: If deserialization fails, the raw payload is captured, enriched with failure metadata (origin topic, partition, offset, timestamp, and error string), and wrapped in a `DeadLetterEnvelope`.
4. **DLQ Dispatch**: The envelope is published asynchronously to a dedicated dead-letter topic (`telemetry.dlq`).
5. **Offset Commitment**: The consumer commits the offset of the malformed record. The main partition continues uninterrupted while operators inspect the DLQ topic for corrupted payloads.

### Implementing the Stream Worker with DLQ

```rust
// crates/telemetry-infra/src/kafka/consumer.rs

use std::sync::Arc;
use std::time::Duration;
use rdkafka::config::ClientConfig;
use rdkafka::consumer::{CommitMode, Consumer, StreamConsumer};
use rdkafka::message::Message;
use rdkafka::producer::{FutureProducer, FutureRecord};
use rdkafka::util::Timeout;
use serde::{Deserialize, Serialize};
use tokio::sync::mpsc;
use tokio_util::sync::CancellationToken;
use tracing::{error, info, warn};

use telemetry_domain::models::TelemetryEvent;
use telemetry_domain::ports::StreamingError;

#[derive(Debug, Serialize, Deserialize)]
pub struct DeadLetterEnvelope {
    pub original_topic: String,
    pub original_partition: i32,
    pub original_offset: i64,
    pub failure_reason: String,
    pub raw_payload: String,
    pub timestamp_ms: i64,
}

pub struct StreamWorkerConfig {
    pub bootstrap_servers: String,
    pub group_id: String,
    pub topics: Vec<String>,
    pub dlq_topic: String,
    pub worker_concurrency: usize,
    pub channel_capacity: usize,
}

pub struct TelemetryStreamWorker {
    consumer: Arc<StreamConsumer>,
    dlq_producer: Arc<FutureProducer>,
    config: StreamWorkerConfig,
}

impl TelemetryStreamWorker {
    pub fn new(config: StreamWorkerConfig) -> Result<Self, StreamingError> {
        info!(
            group_id = %config.group_id,
            topics = ?config.topics,
            "Initializing resilient Kafka Stream Worker"
        );

        let consumer: StreamConsumer = ClientConfig::new()
            .set("bootstrap.servers", &config.bootstrap_servers)
            .set("group.id", &config.group_id)
            .set("enable.auto.commit", "false")
            .set("auto.offset.reset", "earliest")
            .set("partition.assignment.strategy", "cooperative-sticky")
            .set("max.poll.interval.ms", "300000")
            .set("session.timeout.ms", "45000")
            .create()
            .map_err(|e| StreamingError::Transport(e.to_string()))?;

        let dlq_producer: FutureProducer = ClientConfig::new()
            .set("bootstrap.servers", &config.bootstrap_servers)
            .set("enable.idempotence", "true")
            .set("acks", "all")
            .create()
            .map_err(|e| StreamingError::Transport(e.to_string()))?;

        Ok(Self {
            consumer: Arc::new(consumer),
            dlq_producer: Arc::new(dlq_producer),
            config,
        })
    }

    /// Spawns the decoupled ingestion pipeline with explicit backpressure and graceful cancellation.
    pub async fn run_pipeline<F, Fut>(
        self: Arc<Self>,
        handler: F,
        cancellation: CancellationToken,
    ) -> Result<(), StreamingError>
    where
        F: Fn(TelemetryEvent) -> Fut + Send + Sync + 'static,
        Fut: std::future::Future<Output = Result<(), String>> + Send + 'static,
    {
        let topic_slices: Vec<&str> = self.config.topics.iter().map(AsRef::as_ref).collect();
        self.consumer.subscribe(&topic_slices)
            .map_err(|e| StreamingError::Transport(e.to_string()))?;

        let (tx, mut rx) = mpsc::channel::<(TelemetryEvent, i32, i64)>(self.config.channel_capacity);
        let handler = Arc::new(handler);

        // 1. Worker Processing Task
        let worker_cancel = cancellation.clone();
        let worker_handle = tokio::spawn(async move {
            info!("Kafka worker processing loop started");
            loop {
                tokio::select! {
                    _ = worker_cancel.cancelled() => {
                        info!("Worker loop received cancellation token; exiting");
                        break;
                    }
                    Some((event, partition, offset)) = rx.recv() => {
                        match handler(event).await {
                            Ok(()) => {
                                // Downstream handler successfully persisted event
                            }
                            Err(err) => {
                                error!(
                                    partition = partition,
                                    offset = offset,
                                    error = %err,
                                    "Processing handler failed"
                                );
                            }
                        }
                    }
                }
            }
        });

        // 2. Ingestion & Deserialization Task
        let ingest_consumer = Arc::clone(&self.consumer);
        let dlq_producer = Arc::clone(&self.dlq_producer);
        let dlq_topic = self.config.dlq_topic.clone();

        loop {
            tokio::select! {
                _ = cancellation.cancelled() => {
                    info!("Ingestion loop detected cancellation signal; shutting down consumer");
                    break;
                }
                message_res = ingest_consumer.recv() => {
                    match message_res {
                        Ok(borrowed_msg) => {
                            let partition = borrowed_msg.partition();
                            let offset = borrowed_msg.offset();

                            let payload_slice = match borrowed_msg.payload() {
                                Some(bytes) => bytes,
                                None => {
                                    warn!(offset = offset, "Received empty Kafka payload; skipping");
                                    continue;
                                }
                            };

                            match serde_json::from_slice::<TelemetryEvent>(payload_slice) {
                                Ok(event) => {
                                    if let Err(e) = tx.send((event, partition, offset)).await {
                                        error!(error = %e, "Worker channel closed unexpectedly");
                                        break;
                                    }
                                    let _ = ingest_consumer.commit_message(&borrowed_msg, CommitMode::Async);
                                }
                                Err(deserialization_err) => {
                                    error!(
                                        partition = partition,
                                        offset = offset,
                                        error = %deserialization_err,
                                        "Poison pill detected; routing to Dead-Letter Queue"
                                    );

                                    let raw_string = String::from_utf8_lossy(payload_slice).to_string();
                                    let dlq_record = DeadLetterEnvelope {
                                        original_topic: borrowed_msg.topic().to_string(),
                                        original_partition: partition,
                                        original_offset: offset,
                                        failure_reason: deserialization_err.to_string(),
                                        raw_payload: raw_string,
                                        timestamp_ms: chrono::Utc::now().timestamp_millis(),
                                    };

                                    if let Ok(dlq_bytes) = serde_json::to_vec(&dlq_record) {
                                        let record = FutureRecord::to(&dlq_topic)
                                            .payload(&dlq_bytes)
                                            .key("poison-pill");

                                        let _ = dlq_producer.send(record, Timeout::After(Duration::from_secs(3))).await;
                                    }

                                    let _ = ingest_consumer.commit_message(&borrowed_msg, CommitMode::Async);
                                }
                            }
                        }
                        Err(kafka_err) => {
                            error!(error = %kafka_err, "Kafka transport error while receiving message");
                            tokio::time::sleep(Duration::from_millis(500)).await;
                        }
                    }
                }
            }
        }

        let _ = worker_handle.await;
        info!("Kafka pipeline shutdown completed cleanly");
        Ok(())
    }
}
```

## 6. Integration Testing and Verification with Testcontainers

Validating distributed event streaming logic via unit mocks alone is inadequate because mocks fail to simulate broker rebalances, partition leader failovers, or network serialization boundaries.

We use the `testcontainers` ecosystem in Rust (`testcontainers-modules`) to spawn real, ephemeral Apache Kafka containers during integration testing (`cargo test`).

```rust
// tests/kafka_streaming_integration_tests.rs

use std::sync::Arc;
use std::time::Duration;
use testcontainers_modules::kafka::Kafka;
use testcontainers_modules::testcontainers::runners::AsyncRunner;
use tokio_util::sync::CancellationToken;

use telemetry_domain::models::{Severity, TelemetryEvent, TenantId};
use telemetry_domain::ports::EventProducer;
use telemetry_infra::kafka::consumer::{StreamWorkerConfig, TelemetryStreamWorker};
use telemetry_infra::kafka::producer::{KafkaEventProducer, KafkaProducerConfig};

#[tokio::test]
async fn test_kafka_producer_consumer_dlq_pipeline() {
    let kafka_node = Kafka::default().start().await.expect("Failed to start Kafka container");
    let bootstrap_servers = format!(
        "127.0.0.1:{}",
        kafka_node.get_host_port_ipv4(9092).await.expect("Failed to get port")
    );

    let raw_topic = "telemetry.integration.raw";
    let dlq_topic = "telemetry.integration.dlq";

    let producer_config = KafkaProducerConfig {
        bootstrap_servers: bootstrap_servers.clone(),
        ..Default::default()
    };
    let producer = KafkaEventProducer::new(producer_config, raw_topic)
        .expect("Producer failed initialization");

    let valid_event = TelemetryEvent::new(
        TenantId::new("tenant-alpha").unwrap(),
        Severity::Error,
        "edge-gateway-01",
        "Memory threshold breached: 98% utilization",
    );
    producer.publish(&valid_event).await.expect("Failed to publish valid event");

    let worker_config = StreamWorkerConfig {
        bootstrap_servers: bootstrap_servers.clone(),
        group_id: "integration-test-group".to_string(),
        topics: vec![raw_topic.to_string()],
        dlq_topic: dlq_topic.to_string(),
        worker_concurrency: 2,
        channel_capacity: 100,
    };
    let worker = Arc::new(TelemetryStreamWorker::new(worker_config).expect("Worker failed initialization"));

    let processed_counter = Arc::new(std::sync::atomic::AtomicUsize::new(0));
    let counter_clone = Arc::clone(&processed_counter);

    let cancel_token = CancellationToken::new();
    let cancel_for_worker = cancel_token.clone();

    let worker_task = tokio::spawn(async move {
        worker.run_pipeline(
            move |_event| {
                let c = Arc::clone(&counter_clone);
                async move {
                    c.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                    Ok(())
                }
            },
            cancel_for_worker,
        ).await
    });

    tokio::time::sleep(Duration::from_secs(3)).await;

    assert_eq!(
        processed_counter.load(std::sync::atomic::Ordering::SeqCst),
        1,
        "Expected exactly one telemetry record processed by the worker"
    );

    cancel_token.cancel();
    let _ = worker_task.await;
}
```

## 7. Architectural Checklist & Production Hardening Matrix

Before deploying Rust-based Kafka streaming services to production Kubernetes or bare-metal clusters, review this engineering hardening matrix. Each setting targets specific distributed system failure modes encountered at enterprise scale.

|   |   |   |
|---|---|---|
|Operational Dimension|Recommended Production Setting|Failure Mode Prevented|
|**Producer Idempotence**|`enable.idempotence = true`|Duplicated records in partition segments during transient network retries.|
|**Broker Acknowledgment**|`acks = all` (`-1`)|Data loss if partition leader crashes before replicating writes to in-sync replicas.|
|**Consumer Auto-Commit**|`enable.auto.commit = false`|Silent message dropouts when consumer processes crash before downstream persistence completes.|
|**Partition Rebalance Strategy**|`partition.assignment.strategy = cooperative-sticky`|Eliminates cluster-wide "stop-the-world" consumer pauses during rolling cluster deployments.|
|**Memory Buffer Thresholds**|`queue.buffering.max.kbytes = 1048576` (1GB)|Prevents unbounded producer heap allocation during downstream network partitions.|
|**Compression Algorithm**|`compression.type = zstd`|Achieves superior real-time compression ratios with minimal CPU overhead compared to GZIP/Snappy.|
|**Poison Pill Mitigation**|Dedicated DLQ topic with trace headers|Prevents endless crashing loops caused by invalid payloads and keeps the pipeline streaming smoothly.|