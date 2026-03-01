# DATA Type Module — Data Pipeline Projects

**Type ID:** `DATA`
**Activates when:** Project involves ETL, scraping, batch processing, data migration, analytics pipelines, streaming
**Examples:** Web scraper, data warehouse ETL, log aggregation, ML feature pipeline, content migration

---

## Key Concerns

| Concern | Why It Matters |
|---------|---------------|
| Sources | Where data originates (databases, APIs, files, streams, sensors) |
| Transforms | How data changes (cleaning, enrichment, aggregation, joins, dedup) |
| Sinks | Where data lands (warehouses, lakes, APIs, files, dashboards) |
| Scheduling | When processing runs (cron, event-driven, dependency chains) |
| Idempotency | Safe re-runs without duplicates or corruption |
| Monitoring | Detecting failures, data quality issues, freshness problems |
| Backfill | Processing historical data on demand |
| Lineage | Tracking data origin through every transformation |

---

## Phase 2 Additions: Architecture Questions

Ask during solution exploration:

- **Batch vs stream?** Batch (scheduled intervals) or stream (real-time/near-real-time)? Hybrid?
- **Orchestration platform?** Trigger.dev, Airflow, Prefect, cron, custom? Cloud-native (AWS Step Functions, GCP Dataflow)?
- **Idempotency strategy?** Upsert on natural key? Dedup on event ID? Truncate-and-reload?
- **Error recovery?** Dead letter queue? Manual retry? Auto-retry with backoff?
- **Data volume?** Records per run? Growth rate? Does this need distributed processing?
- **Freshness requirements?** Real-time (<1s)? Near-real-time (<5min)? Hourly? Daily?
- **Schema evolution?** How do source schema changes propagate? Additive only? Migration required?

---

## Phase 4 Additions: Flow Mapping

### Flow Representation

Data pipelines use Source → Transform → Sink flows:

```
[Source: API/DB/File]
  → Extract (read, paginate, authenticate)
    → Validate (schema check, null check, dedup)
      → Transform (clean, enrich, aggregate)
        → Load (write, upsert, append)
          → Verify (row counts, checksums, freshness)
            → Notify (success/failure alerts)
```

### Flow Documentation Template

For each pipeline flow:

```yaml
pipeline: "[name]"
trigger: "[cron schedule | event | dependency]"
source:
  type: "[API | database | file | stream]"
  connection: "[connection details]"
  extraction: "[full | incremental | CDC]"
  pagination: "[cursor | offset | none]"
steps:
  - name: "Extract"
    input: "[source format]"
    output: "[intermediate format]"
    failure_mode: "[what happens on source unavailability]"
  - name: "Validate"
    rules: "[schema validation, null checks, range checks]"
    on_invalid: "[reject | quarantine | fix | abort]"
  - name: "Transform"
    operations: "[clean, enrich, aggregate, join]"
    output: "[output format]"
  - name: "Load"
    sink: "[destination]"
    strategy: "[append | upsert | replace | merge]"
    on_conflict: "[overwrite | skip | error]"
verification:
  row_count: "[expected vs actual]"
  checksums: "[column-level integrity]"
  freshness: "[max acceptable age]"
```

### Key Flow Patterns

| Pattern | Description | When to Use |
|---------|-------------|------------|
| Full extract | Read all records every run | Small datasets, no reliable change tracking |
| Incremental | Only new/changed since last run | Large datasets with reliable timestamps |
| CDC | Capture database change events | Real-time sync, event-driven architectures |
| Fan-out | One source to multiple sinks | Multi-destination distribution |
| Fan-in | Multiple sources to one sink | Data consolidation/warehousing |
| Checkpoint | Save progress for resume | Long-running pipelines, unreliable sources |

---

## Phase 7 Additions: Detail Enrichment

### Source Connection Specifications

For each source, specify:
- Connection method (JDBC, REST API, file path, message queue)
- Authentication (API key, OAuth, certificate, IAM role)
- Rate limits (requests/second, concurrent connections)
- Retry behavior (on timeout, on rate limit, on connection error)
- Pagination method (cursor, offset, link header)
- Incremental markers (updated_at column, sequence number, cursor token)

### Transform Rule Specifications

For each transform, specify:
```yaml
transform: "[name]"
input_schema:
  fields:
    - name: "[field]"
      type: "[type]"
      nullable: true|false
output_schema:
  fields:
    - name: "[field]"
      type: "[type]"
      derivation: "[how computed from input]"
rules:
  - "[field] must not be null after transform"
  - "[field] derived as [formula]"
  - "Records with [condition] are filtered out"
  - "Duplicates identified by [key] are merged using [strategy]"
```

### Sink Configuration Specifications

For each sink, specify:
- Write strategy (append, upsert, replace, merge)
- Conflict resolution (on duplicate key: overwrite, skip, error)
- Batch size (records per write operation)
- Transaction behavior (atomic batch, individual records)
- Schema migration (auto-create tables, require pre-existing)

### Scheduling Specifications

```yaml
schedule:
  type: "cron | event | dependency"
  expression: "0 */6 * * *"  # every 6 hours
  timezone: "UTC"
  timeout: "30m"  # max execution time
  retry:
    max_attempts: 3
    backoff: "exponential"
    initial_delay: "30s"
  concurrency: "skip | queue | allow"  # if previous run still active
  dependencies:
    - pipeline: "[upstream pipeline]"
      condition: "success"
```

### Monitoring and Alerting

| Monitor | Threshold | Alert |
|---------|-----------|-------|
| Pipeline failure | Any failure | Immediate (PagerDuty/Slack) |
| Row count anomaly | >20% deviation from baseline | Warning |
| Data freshness | >2x expected interval | Warning → Critical |
| Schema mismatch | Any unexpected column/type | Immediate |
| Processing time | >2x average duration | Warning |
| Dead letter queue | >0 records | Warning |

### Data Quality Rules

```yaml
quality_checks:
  - check: "completeness"
    rule: "null_count(email) / total_rows < 0.01"
    severity: "error"
  - check: "uniqueness"
    rule: "count(distinct id) == count(id)"
    severity: "error"
  - check: "freshness"
    rule: "max(updated_at) > now() - interval '1 hour'"
    severity: "warning"
  - check: "range"
    rule: "all(price > 0 AND price < 1000000)"
    severity: "error"
  - check: "referential"
    rule: "all(user_id IN users.id)"
    severity: "error"
```

---

## Phase 8 Additions: Data Architecture

### Pipeline State Storage

```typescript
// Convex example for pipeline metadata
const pipelineRuns = defineTable({
  pipelineId: v.string(),
  status: v.union(v.literal("running"), v.literal("success"), v.literal("failed"), v.literal("cancelled")),
  startedAt: v.number(),
  completedAt: v.optional(v.number()),
  recordsProcessed: v.number(),
  recordsFailed: v.number(),
  lastCheckpoint: v.optional(v.string()),
  errorMessage: v.optional(v.string()),
  metadata: v.optional(v.any()),
}).index("by_pipeline_status", ["pipelineId", "status"])
  .index("by_started", ["startedAt"]);

const deadLetterQueue = defineTable({
  pipelineId: v.string(),
  sourceRecord: v.any(),
  errorMessage: v.string(),
  errorType: v.string(),
  failedAt: v.number(),
  retryCount: v.number(),
  resolved: v.boolean(),
}).index("by_pipeline_unresolved", ["pipelineId", "resolved"]);
```

### Intermediate Data Schemas

Define schemas for data at each pipeline stage:
- Raw (as extracted from source)
- Validated (after schema/null checks)
- Transformed (after business logic)
- Final (as loaded to sink)

### Checkpoint Format

```yaml
checkpoint:
  pipeline_id: "[id]"
  last_processed: "[cursor/offset/timestamp]"
  records_processed: 0
  batch_number: 0
  saved_at: "[ISO timestamp]"
```

---

## Phase 9 Additions: Test Specification

### Type-Specific Tests

| Test Category | What to Verify | Tool |
|--------------|----------------|------|
| Data quality assertions | Output matches quality rules | Unit test + assertions |
| Idempotency verification | Running pipeline twice produces same result | Integration test |
| Backfill test | Historical data processes correctly | Integration test |
| Schema migration test | Pipeline handles schema changes | Integration test |
| Performance benchmark | Meets throughput/latency SLAs | Load test |
| Checkpoint/resume | Pipeline resumes from checkpoint after failure | Integration test |
| Dead letter queue | Failed records land in DLQ with error context | Integration test |
| End-to-end data flow | Source record appears correctly in sink | E2E test |

### Test Data Strategy

- Use realistic but anonymized sample data
- Include edge cases: nulls, Unicode, large values, timestamps across timezones
- Include invalid records to test validation/rejection
- Maintain separate test fixtures for each pipeline stage

### Idempotency Test Pattern

```yaml
- test: "Pipeline produces identical output on re-run"
  steps:
    - action: "Run pipeline with test data"
      expected: "N records in sink"
    - action: "Run pipeline again with same data"
      expected: "Still N records in sink (no duplicates)"
    - action: "Verify checksums match"
      expected: "All column checksums identical"
  type: integration
```

---

## Phase 10 Additions: Sprint Planning

### Common Phase Ordering

1. **Source connectors** — establish connections, auth, pagination
2. **Raw extraction** — pull data into staging
3. **Validation layer** — schema checks, quality rules
4. **Transform logic** — business rules, enrichment
5. **Sink connectors** — write to destinations
6. **Scheduling** — cron/event triggers, retry logic
7. **Monitoring** — alerting, dashboards, DLQ
8. **Testing** — E2E with real-like data

### File Ownership for Parallel Agents

```yaml
agent-1: { owns: ["src/sources/", "src/extractors/"], readonly: ["src/types/"] }
agent-2: { owns: ["src/transforms/", "src/validators/"], readonly: ["src/types/"] }
agent-3: { owns: ["src/sinks/", "src/loaders/"], readonly: ["src/types/"] }
```

---

## Phase 11 Additions: Project Scaffolding

### Additional Files

| File | Content |
|------|---------|
| `specs/pipeline-definition.md` | Pipeline flows with source/transform/sink specs |
| `specs/data-quality.md` | Quality rules, monitoring thresholds, SLAs |
| `specs/scheduling.md` | Cron expressions, dependencies, retry configs |

### CLAUDE.md Additions

```markdown
### Data Pipeline Rules
- Every pipeline must be idempotent (safe to re-run)
- Checkpoint state every N records for long pipelines
- Dead letter queue for failed records (never silently drop)
- Validate schema at extraction AND before loading
- Log record counts at every stage for reconciliation
```
