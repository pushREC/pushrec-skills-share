# API Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `API`. Load alongside the universal protocol in `references/guide.md`. Covers REST APIs, GraphQL services, webhook receivers, backend services, and any system whose primary interface is HTTP endpoints.

---

## Phase 2: Architecture Questions (Type-Specific)

Supplement the universal architecture questions with these API-specific questions:

1. **API style:** REST (resource-oriented) vs GraphQL (query-oriented) vs gRPC (performance-oriented)? Trade-off: REST = simplest, widest tooling. GraphQL = flexible queries but more complex. gRPC = fastest but requires code generation.
2. **Sync vs async processing:** Do all requests return immediately, or do some trigger background jobs? If async: how does the client poll for status (webhooks, polling endpoint, WebSocket)?
3. **Deployment model:** Serverless functions (Vercel/AWS Lambda), long-running server (Node/Express, Fastify), or managed backend (Convex)? Trade-off: serverless = zero ops but cold starts. Server = full control but infra management.
4. **API versioning strategy:** URL path (`/v1/users`), custom header (`X-API-Version: 2`), or content negotiation (`Accept: application/vnd.api+json;v=2`)? When will breaking changes happen?

---

## Phase 4: Flow Mapping (Type-Specific)

### Endpoint Map

Define the complete API surface as a table:

| Method | Path | Description | Auth | Request Body | Response | Status Codes |
|--------|------|-------------|------|-------------|----------|-------------|
| GET | `/v1/users` | List users | Bearer | - | `UserList` | 200, 401, 403 |
| POST | `/v1/users` | Create user | Bearer | `CreateUser` | `User` | 201, 400, 401, 409 |
| GET | `/v1/users/:id` | Get user | Bearer | - | `User` | 200, 401, 404 |
| PATCH | `/v1/users/:id` | Update user | Bearer | `UpdateUser` | `User` | 200, 400, 401, 404 |
| DELETE | `/v1/users/:id` | Delete user | Bearer | - | - | 204, 401, 404 |

### Request-Response Flows

For each endpoint, map the complete processing pipeline:

```
Request Received
├── Rate limit check → 429 if exceeded
├── Authentication → 401 if invalid
├── Authorization → 403 if forbidden
├── Input validation → 400 if invalid (with field-level errors)
├── Business logic
│   ├── Database query/mutation
│   ├── Side effects (email, webhook, queue)
│   └── Error handling → 500 with error code
├── Response serialization
└── Response sent (with cache headers, pagination metadata)
```

### Authentication Flow

Document the complete auth lifecycle:

```
1. Client obtains token (API key, OAuth, JWT)
2. Client sends token (Authorization: Bearer <token>)
3. Server validates token (signature, expiry, scope)
4. Server extracts identity + permissions
5. Request proceeds or 401/403 returned
```

Specify: token format, expiry duration, refresh mechanism, revocation process.

### Pagination Design

Choose and document pagination strategy:

| Strategy | When to Use | Parameters |
|----------|------------|------------|
| **Cursor-based** | Large datasets, real-time data | `cursor`, `limit` |
| **Offset-based** | Small datasets, random access needed | `page`, `per_page` |
| **Keyset** | Sorted results, no count needed | `after`, `limit`, `sort_by` |

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the most critical phase for API projects. Every response shape, error format, and behavioral detail must be specified to eliminate consumer guesswork.

### Response Shapes

Define every response type in full:

**Success (single resource):**
```json
{
  "data": {
    "id": "usr_abc123",
    "name": "Jane Doe",
    "email": "jane@example.com",
    "role": "admin",
    "createdAt": "2026-03-01T12:00:00Z",
    "updatedAt": "2026-03-01T14:30:00Z"
  }
}
```

**Success (collection with pagination):**
```json
{
  "data": [
    { "id": "usr_abc123", "name": "Jane Doe", "email": "jane@example.com" }
  ],
  "pagination": {
    "cursor": "eyJpZCI6InVzcl9hYmMxMjMifQ",
    "hasMore": true,
    "totalCount": 142
  }
}
```

**Success (empty collection):**
```json
{
  "data": [],
  "pagination": {
    "cursor": null,
    "hasMore": false,
    "totalCount": 0
  }
}
```

### Error Response Format

Standardize ALL errors to one shape:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      { "field": "email", "message": "Email address is required", "code": "REQUIRED" },
      { "field": "name", "message": "Name must be between 1 and 100 characters", "code": "INVALID_LENGTH" }
    ],
    "requestId": "req_xyz789"
  }
}
```

### Error Code Registry

Define every error code with HTTP status, code string, message, and recovery guidance:

| HTTP Status | Error Code | Message | Recovery |
|-------------|-----------|---------|----------|
| 400 | `VALIDATION_ERROR` | Request validation failed | Fix fields listed in `details` array |
| 400 | `INVALID_JSON` | Request body is not valid JSON | Check Content-Type header and body format |
| 401 | `UNAUTHORIZED` | Authentication required | Include valid Bearer token in Authorization header |
| 401 | `TOKEN_EXPIRED` | Authentication token has expired | Refresh token or re-authenticate |
| 403 | `FORBIDDEN` | Insufficient permissions | Required scope: `{scope}`. Contact admin for access |
| 404 | `NOT_FOUND` | Resource not found | Verify the resource ID. It may have been deleted |
| 409 | `CONFLICT` | Resource already exists | A resource with this identifier already exists |
| 422 | `BUSINESS_RULE_VIOLATION` | Operation violates business rules | See `message` for specific rule violated |
| 429 | `RATE_LIMITED` | Too many requests | Retry after `Retry-After` header value (seconds) |
| 500 | `INTERNAL_ERROR` | An unexpected error occurred | Retry the request. If persistent, contact support with `requestId` |
| 503 | `SERVICE_UNAVAILABLE` | Service temporarily unavailable | Retry with exponential backoff |

### Rate Limiting

Specify limits and headers:

```yaml
limits:
  - tier: "free"
    requests_per_minute: 60
    requests_per_day: 1000
  - tier: "pro"
    requests_per_minute: 600
    requests_per_day: 50000

headers_returned:
  X-RateLimit-Limit: "60"           # Max requests in window
  X-RateLimit-Remaining: "42"       # Requests remaining
  X-RateLimit-Reset: "1709312400"   # Unix timestamp when window resets
  Retry-After: "30"                 # Seconds to wait (only on 429)

backoff_strategy: "exponential with jitter, base 1s, max 60s"
```

### Versioning Rules

Document how versions work:

```yaml
strategy: "URL path prefix (/v1/, /v2/)"
current_version: "v1"
deprecation_policy: "6 months notice before removal"
breaking_changes:
  - "Removing a field from a response"
  - "Changing a field type"
  - "Removing an endpoint"
  - "Changing required fields in a request"
non_breaking_changes:
  - "Adding a new optional field to a response"
  - "Adding a new endpoint"
  - "Adding a new optional query parameter"
deprecation_header: "Sunset: Sat, 01 Mar 2027 00:00:00 GMT"
```

### Pagination Specification

Full pagination contract:

```yaml
style: "cursor-based"
default_page_size: 25
max_page_size: 100
request_params:
  cursor: "opaque string from previous response (omit for first page)"
  limit: "integer, 1-100, default 25"
response_fields:
  pagination.cursor: "pass as cursor param for next page, null if no more"
  pagination.hasMore: "boolean, true if more pages exist"
  pagination.totalCount: "integer, total matching records (optional, omit if expensive)"
```

### Webhook Payloads

For each webhook event type:

```yaml
events:
  - type: "user.created"
    description: "Fired when a new user is created"
    payload:
      id: "evt_abc123"
      type: "user.created"
      createdAt: "2026-03-01T12:00:00Z"
      data:
        user:
          id: "usr_xyz789"
          email: "jane@example.com"
          name: "Jane Doe"

  - type: "user.deleted"
    description: "Fired when a user is deleted"
    payload:
      id: "evt_def456"
      type: "user.deleted"
      createdAt: "2026-03-01T14:30:00Z"
      data:
        userId: "usr_xyz789"

signature:
  algorithm: "HMAC-SHA256"
  header: "X-Webhook-Signature"
  format: "sha256=<hex-digest>"
  payload_signed: "raw request body"

retry_policy:
  max_retries: 5
  backoff: "exponential, 1s base, 5 min max"
  timeout: "30 seconds per attempt"
  success_codes: [200, 201, 202, 204]
```

---

## Phase 8: Data Architecture (Type-Specific)

### Request/Response Schemas with Validation

Define TypeScript types (or JSON Schema) for every request and response:

```typescript
// Request types
interface CreateUserRequest {
  name: string;        // 1-100 chars, trimmed, required
  email: string;       // valid email format, unique, required
  role?: "admin" | "member";  // default: "member"
}

// Response types
interface User {
  id: string;          // prefixed: "usr_" + cuid
  name: string;
  email: string;
  role: "admin" | "member";
  createdAt: string;   // ISO 8601 UTC
  updatedAt: string;   // ISO 8601 UTC
}

interface UserListResponse {
  data: User[];
  pagination: PaginationMeta;
}

interface PaginationMeta {
  cursor: string | null;
  hasMore: boolean;
  totalCount: number;
}
```

### Validation Rules Per Field

| Field | Type | Required | Validation | Error Code |
|-------|------|----------|-----------|------------|
| `name` | string | yes | 1-100 chars, trimmed, no leading/trailing whitespace | `INVALID_LENGTH` |
| `email` | string | yes | RFC 5322 format, unique across users | `INVALID_FORMAT`, `CONFLICT` |
| `role` | enum | no | One of: `admin`, `member`. Default: `member` | `INVALID_ENUM` |

### Database Schema (if applicable)

```sql
CREATE TABLE users (
  id TEXT PRIMARY KEY DEFAULT 'usr_' || gen_random_cuid(),
  name TEXT NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
  email TEXT NOT NULL UNIQUE,
  role TEXT NOT NULL DEFAULT 'member' CHECK (role IN ('admin', 'member')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
```

---

## Phase 9: Test Specification (Type-Specific)

### HTTP Integration Tests

Test every endpoint with request/response assertions:

```typescript
import { describe, it, expect } from "vitest";

describe("POST /v1/users", () => {
  it("creates a user with valid input", async () => {
    const response = await fetch("/v1/users", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer test_token" },
      body: JSON.stringify({ name: "Jane Doe", email: "jane@example.com" }),
    });
    expect(response.status).toBe(201);
    const body = await response.json();
    expect(body.data.name).toBe("Jane Doe");
    expect(body.data.id).toMatch(/^usr_/);
  });

  it("returns 400 for missing required fields", async () => {
    const response = await fetch("/v1/users", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer test_token" },
      body: JSON.stringify({}),
    });
    expect(response.status).toBe(400);
    const body = await response.json();
    expect(body.error.code).toBe("VALIDATION_ERROR");
    expect(body.error.details).toContainEqual(
      expect.objectContaining({ field: "name", code: "REQUIRED" })
    );
  });

  it("returns 409 for duplicate email", async () => {
    // Create first user
    await fetch("/v1/users", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer test_token" },
      body: JSON.stringify({ name: "Jane", email: "dupe@example.com" }),
    });
    // Attempt duplicate
    const response = await fetch("/v1/users", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer test_token" },
      body: JSON.stringify({ name: "John", email: "dupe@example.com" }),
    });
    expect(response.status).toBe(409);
  });
});
```

### Contract Tests

Verify API responses match defined schemas:

```typescript
import Ajv from "ajv";
const ajv = new Ajv();

it("GET /v1/users response matches UserList schema", async () => {
  const response = await fetch("/v1/users", {
    headers: { "Authorization": "Bearer test_token" },
  });
  const body = await response.json();
  const valid = ajv.validate(userListSchema, body);
  expect(valid).toBe(true);
});
```

### Auth Flow Tests

```typescript
describe("Authentication", () => {
  it("returns 401 without token", async () => {
    const response = await fetch("/v1/users");
    expect(response.status).toBe(401);
  });

  it("returns 401 with expired token", async () => {
    const response = await fetch("/v1/users", {
      headers: { "Authorization": "Bearer expired_token" },
    });
    expect(response.status).toBe(401);
    const body = await response.json();
    expect(body.error.code).toBe("TOKEN_EXPIRED");
  });

  it("returns 403 for insufficient scope", async () => {
    const response = await fetch("/v1/admin/settings", {
      headers: { "Authorization": "Bearer member_token" },
    });
    expect(response.status).toBe(403);
  });
});
```

### Load Tests

Specify load test scenarios and acceptance thresholds:

```yaml
scenarios:
  - name: "Baseline"
    virtual_users: 10
    duration: "60s"
    thresholds:
      p95_latency: "<200ms"
      error_rate: "<0.1%"

  - name: "Peak load"
    virtual_users: 100
    duration: "120s"
    thresholds:
      p95_latency: "<500ms"
      error_rate: "<1%"

  - name: "Sustained"
    virtual_users: 50
    duration: "600s"
    thresholds:
      p95_latency: "<300ms"
      error_rate: "<0.5%"
      memory_growth: "<10MB"
```

---

## Phase 10: Sprint Planning (Type-Specific)

### Phase Ordering for API Projects

```
Phase 1: Schema + Types (database schema, request/response types, error codes)
Phase 2: Core Endpoints (CRUD operations for primary resources)
Phase 3: Authentication + Authorization (token validation, permission checks)
Phase 4: Advanced Endpoints (search, filtering, aggregation, batch operations)
Phase 5: Webhooks + Async Processing (event emission, background jobs)
Phase 6: Load Testing + Rate Limiting + Monitoring
```

### Parallel Opportunities

Independent resource endpoints can be built in parallel:

```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [schema-types, error-handling-middleware, auth-middleware]
  - name: "Wave 2: Resource Endpoints (parallel)"
    agents: 3
    phases: [users-endpoints, projects-endpoints, billing-endpoints]
    file_ownership:
      agent-1: { owns: ["src/routes/users/", "src/services/users/"], readonly: ["src/middleware/", "src/types/"] }
      agent-2: { owns: ["src/routes/projects/", "src/services/projects/"], readonly: ["src/middleware/", "src/types/"] }
      agent-3: { owns: ["src/routes/billing/", "src/services/billing/"], readonly: ["src/middleware/", "src/types/"] }
  - name: "Wave 3: Integration"
    agents: 1
    phases: [webhooks, async-jobs, cross-resource-queries]
  - name: "Wave 4: Hardening"
    agents: 1
    phases: [load-testing, rate-limiting, monitoring, api-docs-generation]
```

### API-Specific Phase Sizing

- Schema + types: 5-10 min
- Auth middleware: 5-10 min
- CRUD endpoints (per resource): 10-15 min
- Webhook system: 10-15 min
- Load testing setup: 5-10 min
- API documentation generation: 5-10 min

---

## Phase 11: Project Scaffolding (Type-Specific)

### Additional Files for API Projects

**`specs/api-reference.md`** — Contains the full API reference in OpenAPI-aligned format:
- Every endpoint with method, path, description
- Request parameters (path, query, header, body) with types and validation
- Response schemas for every status code
- Authentication requirements per endpoint
- Rate limit information
- Pagination parameters
- Example requests and responses (curl format)

Example structure:
```markdown
### POST /v1/users

Create a new user.

**Authentication:** Bearer token required (scope: `users:write`)

**Request Body:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | yes | 1-100 characters |
| email | string | yes | Valid email, must be unique |

**Response (201):**
| Field | Type | Description |
|-------|------|-------------|
| data.id | string | User ID (usr_ prefix) |
| data.name | string | User's name |

**Example:**
curl -X POST https://api.example.com/v1/users \
  -H "Authorization: Bearer sk_test_..." \
  -H "Content-Type: application/json" \
  -d '{"name": "Jane Doe", "email": "jane@example.com"}'
```

**`specs/error-codes.md`** — Contains:
- Complete error code registry (from Phase 7 enrichment)
- Error response format specification
- Per-error recovery guidance for API consumers
- Error code naming conventions for adding new errors

---

*Type module version: 2.0.0*
*Applies to: REST APIs, GraphQL services, webhook receivers, backend services, microservices*
