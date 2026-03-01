# AUTO Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `AUTO`. Load alongside the universal protocol in `references/guide.md`.

An automation workflow connects triggers to action chains, executing business logic across systems without human intervention. Platforms include Make.com, n8n, Trigger.dev, cron jobs, AWS Step Functions, and custom orchestrators. The defining challenge is reliability: workflows must handle failures, retries, and partial completions gracefully.

---

## Phase 2: Architecture Questions (Type-Specific)

In addition to the universal architecture questions (build vs buy, simplest approach, riskiest assumption), ask:

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | **What orchestration platform?** Make.com, n8n, Trigger.dev, cron, AWS Step Functions, custom? | Platform determines available primitives, deployment model, and cost structure. |
| 2 | **What is the error recovery strategy?** Retry? Halt and alert? Compensating transactions? Dead letter queue? | Without recovery strategy, partial completions corrupt data or cause duplicates. |
| 3 | **What monitoring is required?** Alerts on failure? Dashboard? Audit log? SLA tracking? | Silent failures are the most dangerous failure mode. Monitoring must be designed in, not bolted on. |
| 4 | **Are operations idempotent?** Can every action be safely retried without duplicates? | Network failures cause retries. Non-idempotent actions create duplicate orders, double charges, etc. |
| 5 | **What is the expected volume?** Events per minute/hour/day? Peak vs average? Burst patterns? | Volume determines whether the workflow needs queuing, rate limiting, batching, or synchronous processing. |

---

## Phase 4: Flow Mapping (Type-Specific)

Automation workflows use **trigger-action chain flows** with explicit error recovery and conditional branching.

### Flow Patterns

**Happy path:** `TRIGGER → FILTER → ACTION 1 → ACTION 2 → ACTION 3 → COMPLETE` (each action has SUCCESS/FAILURE branch)

**Per-step detail:** Input (field mapping from previous step) | Action (API call, transform, decision) | Output (field names + types) | Failure modes (timeout, 4xx/5xx, data error, rate limited) | Retry policy | Idempotency strategy

**Error recovery:** `ERROR → LOG → RETRY eligible? → YES: backoff+retry → MAX RETRIES? → DLQ+ALERT | NO: COMPENSATE? → UNDO prior steps | ALERT (manual)`

**Branching:** `DECISION {condition} → BRANCH A | B | DEFAULT`
**Parallelism:** `FORK → PARALLEL 1,2,3 → JOIN (all|first|N) → MERGE → NEXT`

### Key Edge Cases to Map

- Trigger fires twice for same event (deduplication)
- Action succeeds but confirmation lost (at-least-once delivery)
- Workflow exceeds expected duration (workflow-level timeout)
- External service down for extended period (circuit breaker)
- Data format changes in external service (schema drift)

---

## Phase 7: Detail Enrichment (Type-Specific)

Every element below must be fully specified in the PRD.

### 7.1 Trigger Specifications

```yaml
trigger:
  name: "{trigger_name}"
  source: "{where the event comes from}"
  type: "webhook | schedule | event | manual | file-watch | queue"
  webhook:
    endpoint: "{URL path}"
    method: "POST"
    validation:
      signature_header: "X-Signature-256"
      algorithm: "HMAC-SHA256"
      secret_source: "{env var}"
    idempotency_key: "{header or payload field for dedup}"
    payload_schema: "{reference to schema}"
  schedule:
    cron: "0 */6 * * *"
    timezone: "UTC"
    catch_up: true | false
    max_catch_up: 3
  filter:
    condition: "{expression that must be true to proceed}"
    on_skip: "log | ignore"
  debounce:
    window: "{seconds}"
  throttle:
    max_per_period: "{N per M seconds}"
```

### 7.2 Action Specifications

```yaml
action:
  name: "{action_name}"
  type: "api-call | transform | decision | notification | file-operation | queue-publish"
  input_mapping:
    field_name: "{{previous_step.output.field}}"
    static_field: "hardcoded_value"
  execution:
    description: "{what this action does}"
    target: "{API endpoint, file path, queue name}"
    method: "{HTTP method if API call}"
    headers: { }
    body_template: "{template with mapped fields}"
  output_mapping:
    result_field: "{{response.body.field}}"
    status_field: "{{response.status}}"
  error_handling:
    on_4xx: "skip | fail | retry"
    on_5xx: "retry | fail"
    on_timeout: "retry | fail"
    on_parse_error: "fail | use_default"
  timeout: "{seconds}"
  idempotent: true | false
  idempotency_strategy: "natural | key-based | dedup-cache | none"
  idempotency_key: "{{trigger.event_id}}-{action_name}"
```

### 7.3 Idempotency Design

Every action must declare its idempotency category. Retrying without safeguards causes duplicates, double-charges, or corrupted state.

**Category 1 -- Naturally Idempotent** (safe to retry, no extra work):
```yaml
- action: get_order_status      # GET request — always returns same result
  idempotent: true
  idempotency_strategy: "natural"
- action: upsert_customer        # PUT with natural key — same email updates same record
  idempotent: true
  idempotency_strategy: "natural"
```

**Category 2 -- Idempotent-by-Design** (safe only with idempotency key or dedup cache):
```yaml
- action: create_order            # POST — use idempotency key to prevent duplicates
  idempotent: false
  idempotency_strategy: "key-based"
  idempotency_key: "order-{{trigger.payment_intent_id}}"
- action: enqueue_task            # Queue publish — check dedup cache before executing
  idempotent: false
  idempotency_strategy: "dedup-cache"
  dedup_cache: { key: "task-{{trigger.event_id}}", ttl_seconds: 3600 }
```

**Category 3 -- Non-Idempotent** (retries cause side effects; require explicit protection):
```yaml
- action: send_confirmation_email  # Without dedup, retry sends email twice
  idempotent: false
  idempotency_strategy: "dedup-cache"
  dedup_cache: { key: "email-{{order_id}}-confirmation", ttl_seconds: 86400 }
- action: charge_credit_card       # Stripe supports Idempotency-Key — always send it
  idempotent: false
  idempotency_strategy: "key-based"
  idempotency_key: "charge-{{payment_intent_id}}"
```

**Deduplication Cache Schema:**
```yaml
dedup_cache:
  table: idempotency_cache
  columns:
    key: "string (primary key)"         # e.g., "order-pi_abc123"
    result: "JSON"                       # cached response from first execution
    status: "enum: pending | complete | failed"
    created_at: "datetime"
    expires_at: "datetime"
  behavior:
    on_cache_hit_complete: "return cached result, skip execution"
    on_cache_hit_pending: "wait for completion, then return result"
    on_cache_hit_failed: "allow retry (treat as cache miss)"
    on_cache_miss: "insert pending row, execute, update to complete"
```

### 7.4 Retry Logic

```yaml
retry:
  strategy: "exponential-backoff | fixed-interval | custom"
  max_attempts: 3
  initial_delay: "{seconds}"
  backoff_multiplier: 2
  max_delay: "{seconds — cap for exponential}"
  jitter: true
  retry_on: ["5xx", "timeout", "connection_error"]
  do_not_retry_on: ["4xx", "validation_error", "authentication_error"]
  before_retry:
    - "check dedup cache — skip if result exists"
    - "verify idempotency key not already consumed"
  dead_letter:
    enabled: true
    destination: "{queue name or storage path}"
    retention: "{days}"
    alert_on_dlq: true
    replay_mechanism: "manual | automatic-after-fix"
    message_format:
      original_event: "full trigger payload"
      failed_step: "step name"
      attempts: "array of attempt timestamps and errors"
      last_error: "error message + stack trace"
```

### 7.5 Timeout Handling

```yaml
timeouts:
  per_step:
    default: "{seconds}"
    overrides: { step_name: "{seconds}" }
  workflow_total: "{seconds — max end-to-end time}"
  on_step_timeout: "retry | skip | fail-workflow"
  on_workflow_timeout: "kill-running-steps | wait-for-current | alert-only"
  cleanup_on_timeout: ["{release locks, send notification}"]
```

### 7.6 Conditional Branching

```yaml
conditions:
  - name: "{decision_point_name}"
    expression: "{{step_output.field}} == 'value'"
    branches:
      - label: "{branch A}"
        condition: "{{field}} > 100"
        target: "{next_step}"
      - label: "{branch B}"
        condition: "{{field}} <= 100"
        target: "{other_step}"
      - label: "default"
        condition: "true"
        target: "{fallback_step}"
```

### 7.7 Monitoring and Alerting

```yaml
monitoring:
  alerts:
    - name: "Workflow failure"
      condition: "workflow.status == 'failed'"
      channel: "{email | Slack | Discord | PagerDuty}"
      severity: "critical"
      message_template: "Workflow {name} failed at step {step}: {error}"
    - name: "High latency"
      condition: "workflow.duration > {threshold_seconds}"
      severity: "warning"
    - name: "Dead letter queue growing"
      condition: "dlq.size > {threshold}"
      severity: "critical"
  dashboard:
    metrics:
      - "executions_per_period (success, failure, filtered)"
      - "average_duration_per_step"
      - "error_rate_per_step / retry_count_per_step"
      - "dlq_size / idempotency_cache_hit_rate"
      - "trigger_to_completion_latency"
  logging:
    level: "info"
    per_step: true
    include_payload: "redacted | full | none"
    retention: "{days}"
```

### 7.8 Rate Limiting

```yaml
rate_limits:
  per_trigger:
    max_concurrent_executions: "{N}"
    max_per_minute: "{N}"
    queue_overflow: "drop | queue | reject"
  per_action:
    action_name:
      max_per_minute: "{N — respect external API limits}"
      max_concurrent: "{N}"
      backpressure: "slow-trigger | queue | drop"
  global:
    max_workflow_instances: "{N}"
    cost_budget: { max_per_day: "{amount}", alert_at: "{percentage}" }
```

### 7.9 Webhook Specifications

```yaml
webhooks:
  incoming:
    - endpoint: "{path}"
      validation: { method: "HMAC-SHA256", header: "{signature header}" }
      idempotency: { key_source: "{header or payload field}", dedup_window: "{seconds}" }
      payload_schema: "{reference}"
      response:
        success: { status: 200, body: { received: true } }
        invalid: { status: 400, body: { error: "validation failed" } }
  outgoing:
    - name: "{webhook name}"
      target: "{URL}"
      retry: { max_attempts: 3, backoff: "exponential" }
      timeout: "{seconds}"
      signing: { method: "HMAC-SHA256", secret_source: "{env var}" }
```

### 7.10 Complete Workflow Example

After specifying individual sections, combine into one worked example showing how all pieces fit together:

```yaml
workflow: "New Stripe Payment → Process Order → Send Confirmation"

trigger:
  source: "Stripe"
  type: "webhook"
  endpoint: "/webhooks/stripe"
  validation: { header: "Stripe-Signature", algorithm: "HMAC-SHA256", secret: "STRIPE_WEBHOOK_SECRET" }
  idempotency_key: "{{payload.data.object.id}}"
  filter: "type == 'payment_intent.succeeded' AND amount > 0"

steps:
  - action: validate_payment
    type: api-call
    target: "GET /v1/payment_intents/{{trigger.payment_intent_id}}"
    idempotent: true                              # naturally idempotent (GET)
    idempotency_strategy: natural
    output: [payment_id, amount, customer_email]
    error: { on_4xx: fail, on_5xx: retry }
    retry: { max: 3, backoff: exponential, initial: 1s }

  - action: create_order
    type: api-call
    target: "POST /orders"
    idempotent: false
    idempotency_strategy: key-based
    idempotency_key: "order-{{payment_id}}"       # sent as Idempotency-Key header
    input: { payment_id, amount, email: customer_email }
    output: [order_id]
    error: { on_4xx: fail, on_5xx: retry }
    retry: { max: 3, backoff: exponential, initial: 2s }

  - action: send_confirmation_email
    type: notification
    target: "POST /v3/mail/send"
    idempotent: false
    idempotency_strategy: dedup-cache
    dedup_key: "email-confirm-{{order_id}}"       # prevents duplicate emails on retry
    dedup_ttl: 86400
    input: { to: customer_email, order_id, amount }
    error: { on_4xx: fail, on_5xx: retry }
    retry: { max: 2, backoff: fixed, interval: 5s }

error_handling:
  validate_payment failure: "fail workflow — cannot proceed without valid payment"
  create_order failure: "retry with idempotency key → DLQ if exhausted"
  send_confirmation failure: "DLQ for manual resend — order exists, do NOT roll back"
  workflow_failure:
    alert: { channel: slack, severity: critical }
    dead_letter: { destination: "dlq-stripe-payments", include: [trigger, outputs, errors] }

state: { persist_after: "each step", model: "immutable snapshots", recovery: "replay from last snapshot" }
monitoring: { alert_on_failure: true, alert_on_dlq: true, sla_target: 30s }
```

---

## Phase 8: Data Architecture (Type-Specific)

### 8.1 Webhook Payload Schemas

For each incoming webhook, define a JSON Schema: `{ event: string (enum), data: object, timestamp: datetime, idempotency_key: string }` with `required: [event, data]`. Use `$schema: draft-07`.

### 8.2 Execution State Model

Execution state uses **immutable snapshots** (event-sourced). Each step completion produces a new snapshot. Failed steps leave the previous snapshot intact for recovery.

**State lifecycle:**
```
Trigger → snapshot_0 (trigger payload + metadata)
  → Step 1 completes → snapshot_1 (adds step_1 output)
    → Step 2 completes → snapshot_2 (adds step_2 output)
      → Step 3 fails → NO new snapshot (snapshot_2 is last good state)
        → Recovery: replay from snapshot_2, re-execute step 3
```

**When state persists:** AFTER each step completion (success) | BEFORE retry attempts (metadata) | ON workflow failure (error context for DLQ) | NOT during step execution (transient).

```typescript
interface ExecutionSnapshot {
  id: string;
  executionId: string;
  stepIndex: number;
  stepName: string;
  status: "running" | "completed" | "failed" | "timed_out";
  triggerPayload: Record<string, unknown>;
  stepOutputs: Record<string, unknown>;    // accumulated outputs from all completed steps
  createdAt: number;
}

interface WorkflowExecution {
  id: string;
  workflowName: string;
  triggerId: string;                       // idempotency key from trigger
  status: "running" | "completed" | "failed" | "timed_out" | "dead_lettered";
  currentStep: string;
  snapshots: ExecutionSnapshot[];
  startedAt: number;
  completedAt?: number;
  error?: { step: string; message: string; attempts: number; lastAttemptAt: number };
}
```

**SQL tables:** `workflow_executions` (id, workflow_name, trigger_id UNIQUE, status, current_step, started_at, completed_at, error_*) | `execution_snapshots` (id, execution_id FK, step_index, step_name, step_output JSONB, accumulated_state JSONB, created_at, UNIQUE execution_id+step_index) | `idempotency_cache` (key PK, result JSONB, status, created_at, expires_at)

**State recovery after restart:**
1. Query `workflow_executions WHERE status = 'running'`
2. Load latest `execution_snapshot` (highest `step_index`) per execution
3. Resume from `step_index + 1` using `accumulated_state` as input
4. Check `idempotency_cache` for non-idempotent actions before re-executing
5. Mark execution `failed` if recovery itself fails (prevent infinite loops)

### 8.3 Queue Message Schema

`{ message_id: UUID, workflow_id, step, payload: {}, metadata: { attempt, max_attempts, enqueued_at, process_after } }`

### 8.4 Trigger Event Schemas

Per trigger type: `webhook_event` (source, fields, example) | `schedule_event` (scheduled_time, execution_number, is_catch_up) | `manual_event` (triggered_by, parameters)

---

## Phase 9: Test Specification (Type-Specific)

### 9.0 Test Environment Setup

Define how external dependencies are isolated before writing tests:

```yaml
mock_strategy:
  http_services:
    tool: "MSW (Mock Service Worker) | nock | WireMock"
    pattern: "Intercept HTTP requests to external APIs, return controlled responses"
    idempotency_mock: "Track seen idempotency keys, return cached result on duplicate"
  webhooks:
    tool: "Custom test harness that signs payloads with test secret"
    tests: "Valid signature, invalid signature, missing signature, replay attack"
  queues:
    tool: "In-memory queue replacement that captures published messages"
  time:
    tool: "Fake timers (vitest/jest) for schedule triggers, timeouts, TTL expiry"
```

### 9.1 Trigger Tests

```yaml
- test: "Webhook processes valid payload"
  type: integration
  given: { endpoint: "/webhooks/stripe", payload: valid, signature: valid_HMAC }
  then: ["Response 200", "Workflow starts", "First action receives mapped input"]

- test: "Webhook rejects invalid signature"
  type: integration
  given: { endpoint: "/webhooks/stripe", payload: valid, signature: "invalid" }
  then: ["Response 401", "No workflow starts", "Security log entry"]

- test: "Webhook rejects missing signature"
  type: integration
  given: { endpoint: "/webhooks/stripe", payload: valid, signature: absent }
  then: ["Response 401", "No workflow starts"]

- test: "Duplicate webhook deduplicated"
  type: integration
  steps:
    - send webhook with idempotency_key "evt_abc123" → workflow executes
    - send identical webhook with same key → "200 but no second execution"

- test: "Schedule trigger fires at correct time"
  type: unit
  given: { cron: "0 */6 * * *", fake_timers: true }
  then: ["Fires at 12:00, not at 12:05, fires again at 18:00"]
```

### 9.2 Action Chain Tests

```yaml
- test: "Happy path: full workflow completes"
  type: e2e
  given: { trigger: valid_event, external_services: "all mocked healthy" }
  then:
    - "All steps execute in order"
    - "Final output matches expected"
    - "Status is 'completed'"
    - "N execution snapshots exist (one per step)"

- test: "Data flows correctly between steps"
  type: integration
  given: { step_1_output: { payment_id: "pi_123", amount: 2999 } }
  then: ["step_2 request body contains payment_id 'pi_123' and amount 2999"]
```

### 9.3 Error Recovery Tests

```yaml
- test: "Step failure triggers retry with exponential backoff"
  type: integration
  given: { step_2: "500 for attempts 1-2, 200 on attempt 3", fake_timers: true }
  then: ["Retry 1 after 2s", "Retry 2 after 4s", "Attempt 3 succeeds", "Workflow completes"]

- test: "Max retries exceeded sends to DLQ"
  type: integration
  given: { step_2: "persistent 500" }
  then: ["Retried max_attempts times", "DLQ contains trigger+outputs+errors", "Alert sent"]

- test: "4xx errors do not retry"
  type: unit
  given: { step_2: "400 Bad Request" }
  then: ["No retry", "Workflow fails immediately at step 2"]

- test: "DLQ message replayed successfully"
  type: integration
  steps:
    - fire trigger, step 2 exhausts retries → message in DLQ
    - fix service, replay DLQ message → workflow resumes and completes
```

### 9.4 Idempotency Tests

```yaml
- test: "Key-based idempotent action returns same result on retry"
  type: integration
  steps:
    - execute create_order with key "order-pi_123" → order_id "ord_456"
    - execute again with same key → same order_id, no duplicate created

- test: "Dedup cache prevents duplicate side effects"
  type: unit
  steps:
    - execute send_email, dedup key "email-ord_456" → email sent, cache entry created
    - execute again with same key → email NOT sent, cached result returned

- test: "Expired dedup cache allows re-execution"
  type: unit
  given: { fake_timers: true }
  steps:
    - execute action, key "task-evt_789", TTL 3600s → cache entry
    - advance 3601s → execute again → action runs (cache expired)
```

### 9.5 Timeout + Rate Limiting Tests

```yaml
- test: "Step timeout cancels and triggers configured action"
  type: integration
  given: { step_2: "hangs 20s", timeout: 15, fake_timers: true }
  then: ["Step cancelled at 15s", "on_step_timeout action fired"]

- test: "Workflow timeout kills running steps"
  type: e2e
  given: { each_step: "25s", workflow_timeout: 60, fake_timers: true }
  then: ["Workflow timed_out at 60s", "Cleanup executed", "Alert sent"]

- test: "Rate limiter enforces max concurrent"
  type: integration
  given: { max_concurrent: 5, workflow_duration: "10s" }
  then: ["5 concurrent execute", "6th queued until one completes"]

- test: "Rate limiter returns 429 when queue full"
  type: integration
  given: { max_concurrent: 5, queue_overflow: "reject", queue: "full" }
  then: ["Response 429", "Retry-After header present"]
```

### 9.6 State Recovery Tests

```yaml
- test: "Workflow recovers from restart at last completed step"
  type: integration
  steps:
    - fire trigger, steps 1-2 complete, crash before step 3
    - restart engine → finds running execution → loads snapshot_2
    - resumes at step 3 → workflow completes
  verify: ["No steps re-executed", "Idempotency cache checked for step 3"]
```

---

## Phase 10: Sprint Planning (Type-Specific)

```yaml
phases:
  - phase: "Phase 1: Trigger Setup"
    goal: "Configure trigger and validate it fires"
    deliverable: "Trigger receives events and logs them"
    verification: "Send test webhook, confirm log entry with parsed payload"
    estimated_agent_time: "5-10 min"

  - phase: "Phase 2: Core Action Chain"
    goal: "Implement happy-path action chain from trigger to final output"
    deliverable: "Workflow completes end-to-end with valid input"
    verification: "Fire trigger with test data, all steps execute, output matches expected"
    depends_on: ["Phase 1"]
    estimated_agent_time: "10-15 min"

  - phase: "Phase 3: Idempotency + State Management"
    goal: "Add idempotency keys, dedup cache, execution state snapshots"
    deliverable: "Duplicate triggers produce no duplicates; state persists per step"
    verification: "Fire same trigger twice — no duplicate. Kill mid-workflow, restart, resume from snapshot."
    depends_on: ["Phase 2"]
    estimated_agent_time: "10-15 min"

  - phase: "Phase 4: Error Handling + Retry Logic"
    goal: "Add retry policies, DLQ, error classification per action"
    deliverable: "All failure modes handled without crashes or duplicates"
    verification: "5xx retries with backoff, 4xx fails immediately, max retries → DLQ with full context"
    depends_on: ["Phase 3"]
    estimated_agent_time: "10-15 min"

  - phase: "Phase 5: Branching + Parallelism"
    goal: "Decision points, branch logic, parallel fan-out/fan-in"
    deliverable: "All branches execute correctly; parallel branches join properly"
    verification: "Test each branch condition, verify correct path and join behavior"
    depends_on: ["Phase 2"]
    estimated_agent_time: "10-15 min"

  - phase: "Phase 6: Monitoring + Alerting"
    goal: "Logging, metrics, dashboards, alert rules"
    deliverable: "Failures trigger alerts; dashboard shows metrics; DLQ tracked"
    verification: "Trigger failure → alert fires in <60s. Dashboard shows count, duration, error rate."
    depends_on: ["Phase 4"]
    estimated_agent_time: "5-10 min"

  - phase: "Phase 7: End-to-End Tests"
    goal: "Full test suite with mocks and edge cases"
    deliverable: "All Phase 9 test scenarios pass"
    verification: "17+ tests pass: 3 trigger, 2 chain, 4 error, 3 idempotency, 2 timeout, 2 rate limit, 1 recovery"
    depends_on: ["Phase 5", "Phase 6"]
    estimated_agent_time: "10-15 min"
```

**Parallel:** Phases 4 and 5 can run in parallel. Phase 3 must complete before Phase 4 (retry depends on idempotency). All others sequential.

---

## Phase 11: Project Scaffolding (Type-Specific)

### Directory Structure

```
1-Projects/{project-name}/
├── specs/
│   ├── workflow-definitions.md       # Workflow spec (diagram, steps, errors, monitoring)
│   └── trigger-map.md               # All triggers with validation, filters, dedup
├── src/
│   ├── triggers/                     # One file per trigger source
│   │   ├── stripe-webhook.ts         # Webhook handler + signature validation
│   │   └── daily-schedule.ts         # Cron trigger configuration
│   ├── actions/                      # One file per action step
│   │   ├── validate-payment.ts
│   │   ├── create-order.ts
│   │   └── send-confirmation.ts
│   ├── handlers/                     # Error recovery + infrastructure
│   │   ├── error-handler.ts          # Error classification + routing
│   │   ├── dead-letter.ts            # DLQ produce + consume + replay
│   │   └── compensator.ts            # Compensating transactions
│   ├── lib/                          # Shared utilities
│   │   ├── idempotency.ts            # Dedup cache (check/set/expire)
│   │   ├── state.ts                  # Execution snapshot persistence
│   │   ├── retry.ts                  # Retry engine (backoff, jitter)
│   │   └── rate-limiter.ts           # Rate limit buckets
│   └── config.ts                     # Workflow definitions (steps, mappings, timeouts)
├── tests/
│   ├── unit/                         # Retry math, field mapping, conditions
│   ├── integration/                  # Multi-step with mocked services
│   ├── e2e/                          # Full workflow with test triggers
│   └── mocks/                        # MSW handlers, queue stubs, fake timers
│       ├── stripe.ts
│       ├── order-service.ts
│       └── email-service.ts
```

### Platform-Specific Additions

| Platform | Additional Files |
|----------|-----------------|
| Trigger.dev | `src/trigger/` with task definitions, `trigger.config.ts` |
| Make.com | `specs/make-scenario.json` (exportable blueprint) |
| n8n | `specs/n8n-workflow.json` (exportable workflow) |
| Cron | `specs/crontab` + `src/scripts/` |
| AWS Step Functions | `specs/state-machine.asl.json`, `cdk/` or `sam/` |

### Spec File Contents

**workflow-definitions.md:** Mermaid diagram, trigger spec, step table (name, type, input, output, idempotent, timeout), error handling table (step, on_4xx, on_5xx, max_retries, DLQ), conditional branches, rate limits, monitoring rules.

**trigger-map.md:** Per trigger: type, source, endpoint, validation method, filter condition, idempotency key, dedup window, throttle config, target workflow.
