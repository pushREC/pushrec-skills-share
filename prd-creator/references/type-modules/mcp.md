# MCP Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `MCP`. Load alongside the universal protocol in `references/guide.md`.

An MCP (Model Context Protocol) server exposes tools, resources, and prompts to AI agents. MCP servers communicate over transports (stdio, SSE, or HTTP) and follow a standardized protocol for tool invocation, resource discovery, and prompt rendering.

---

## Phase 2: Architecture Questions (Type-Specific)

In addition to the universal architecture questions, ask these MCP-specific questions:

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | **What transport type?** Stdio (local subprocess), SSE (server-sent events), or HTTP (stateless request/response)? | Transport determines deployment model, latency, and connection management. Stdio is simplest for local tools. SSE supports streaming. HTTP is stateless and scalable. |
| 2 | **Tool-focused, resource-focused, or prompt-focused?** Does the server primarily expose callable tools, readable resources, or reusable prompt templates? | This determines the dominant pattern in the codebase. Most servers are tool-focused, but resource servers (file systems, databases) and prompt servers (template libraries) have different architectures. |
| 3 | **What auth model?** No auth (local stdio), API key, OAuth, or token-based? | Auth complexity drives middleware design. Stdio servers often need no auth. Remote servers need auth on every request. |
| 4 | **Stateful or stateless?** Does the server maintain session state between invocations, or is each call independent? | Stateful servers need session management, cleanup, and crash recovery. Stateless servers are simpler but may need external state stores. |
| 5 | **What is the concurrency model?** Single-client or multi-client? Sequential or parallel tool execution? | Multi-client servers need request isolation. Parallel execution needs thread safety or async handling. |

---

## Phase 4: Flow Mapping (Type-Specific)

MCP servers have three primary flow categories: tool invocation, resource access, and prompt rendering.

### Tool Invocation Flow

```
Client sends tools/call request
  → Server validates tool name exists
    → Server validates input against JSON Schema
      → Server executes tool logic
        → SUCCESS: Return result (text, image, or embedded resource)
        → ERROR: Return structured error (code + message)
```

For each tool, map:
```
TOOL: {tool_name}
├── Input Validation: [JSON Schema constraints checked]
├── Execution: [what the tool does — external calls, computation, file I/O]
├── Success Output: [result format — text content, base64 image, resource URI]
├── Error Paths:
│   ├── Invalid input: [schema validation error → error response]
│   ├── External failure: [API down, timeout → error response with code]
│   ├── Permission denied: [auth failure → error response]
│   └── Rate limited: [exceeded limits → error response with retry-after]
└── Side Effects: [state changes, file writes, external API calls]
```

### Resource Access Flow

```
Client sends resources/list request
  → Server returns resource list (URI, name, MIME type, description)

Client sends resources/read request with URI
  → Server validates URI matches known pattern
    → Server fetches/generates resource content
      → SUCCESS: Return content (text or blob with MIME type)
      → ERROR: Return resource-not-found error
```

### Prompt Rendering Flow

```
Client sends prompts/list request
  → Server returns prompt list (name, description, arguments)

Client sends prompts/get request with name + arguments
  → Server validates arguments
    → Server renders prompt template with arguments
      → SUCCESS: Return rendered messages array
      → ERROR: Return invalid-arguments error
```

### Server Lifecycle Flow

```
Server initialization
  → Transport setup (stdio pipe / SSE endpoint / HTTP listener)
    → Capability advertisement (tools, resources, prompts)
      → Ready for requests
        → Handle requests (concurrent or sequential)
          → Shutdown signal received
            → Cleanup (close connections, flush state)
              → Exit
```

### Key Edge Cases to Map

- Client disconnects mid-execution (cleanup required?)
- Tool execution exceeds timeout
- Concurrent calls to the same stateful tool
- Resource content changes between list and read
- Server crash recovery (state restoration)

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the largest section. Every element below must be fully specified in the PRD.

### 7.1 Tool Definitions

For each tool the server exposes:

```yaml
tool:
  name: "{tool_name}"            # lowercase, snake_case or kebab-case
  description: >
    {one-paragraph description — this is shown to the AI agent
    for tool selection, so clarity matters enormously}
  inputSchema:
    type: object
    properties:
      param_name:
        type: "{json_schema_type}"
        description: "{what this parameter controls}"
        enum: ["{valid_values}"]   # if applicable
        default: "{default_value}" # if applicable
    required: ["{required_params}"]
    additionalProperties: false
  output:
    success:
      format: "{text | image | resource}"
      content_type: "{MIME type if applicable}"
      example: "{concrete example of success output}"
    error:
      codes:
        - code: "{error_code}"
          message: "{human-readable message}"
          when: "{condition that triggers this error}"
  side_effects:
    - "{description of any state changes or external calls}"
  idempotent: true | false
  estimated_duration: "{typical execution time}"
```

### 7.2 Transport Configuration

Define the transport layer completely:

**Stdio Transport:**
```yaml
transport:
  type: stdio
  command: "{executable command}"
  args: ["{arg1}", "{arg2}"]
  env:
    KEY: "{value or reference to env var}"
  working_directory: "{path}"
```

**SSE Transport:**
```yaml
transport:
  type: sse
  endpoint: "{URL}"
  headers:
    Authorization: "Bearer {token_source}"
  reconnect_interval: "{milliseconds}"
  heartbeat_interval: "{milliseconds}"
```

**HTTP Transport:**
```yaml
transport:
  type: http
  base_url: "{URL}"
  headers:
    Authorization: "Bearer {token_source}"
  timeout: "{milliseconds}"
```

### 7.3 Resource Definitions

For each resource the server exposes:

```yaml
resource:
  uri_template: "{scheme}://{path_pattern}"
  name: "{human-readable name}"
  description: "{what this resource provides}"
  mime_type: "{MIME type}"
  listing_behavior: "static | dynamic"
  example_uris:
    - "{concrete URI example 1}"
    - "{concrete URI example 2}"
  content_generation: "{how content is produced — file read, API call, computation}"
```

### 7.4 Prompt Definitions

For each prompt template the server exposes:

```yaml
prompt:
  name: "{prompt_name}"
  description: "{what this prompt helps with}"
  arguments:
    - name: "{arg_name}"
      description: "{what this argument controls}"
      required: true | false
  template: |
    {the actual prompt template with {arg_name} placeholders}
  output_messages:
    - role: "user | assistant"
      content: "{rendered content structure}"
```

### 7.5 Error Responses

Define the complete error taxonomy:

| Error Code | HTTP-Equivalent | When | Message Pattern | Recovery |
|------------|----------------|------|-----------------|----------|
| InvalidParams | 400 | Input fails schema validation | "Parameter '{name}': {violation}" | Fix input |
| MethodNotFound | 404 | Unknown tool/resource/prompt name | "Unknown tool: '{name}'" | Check available tools |
| InternalError | 500 | Server-side failure | "Internal error: {detail}" | Retry or report |
| Timeout | 408 | Execution exceeded limit | "Tool execution timed out after {ms}ms" | Retry with smaller input |
| RateLimited | 429 | Too many requests | "Rate limit exceeded. Retry after {seconds}s" | Wait and retry |
| Unauthorized | 401 | Invalid or missing credentials | "Authentication required" | Provide valid credentials |

### 7.6 Rate Limiting and Concurrency

```yaml
limits:
  max_concurrent_requests: {number}
  per_tool_limits:
    tool_name:
      max_per_minute: {number}
      max_concurrent: {number}
  global:
    max_per_minute: {number}
    burst_size: {number}
  queue_behavior: "reject | queue | drop-oldest"
```

### 7.7 Server Metadata

```yaml
server:
  name: "{server_name}"
  version: "{semver}"
  capabilities:
    tools: true | false
    resources: true | false
    prompts: true | false
    logging: true | false
  protocol_version: "{MCP protocol version}"
```

---

## Phase 8: Data Architecture (Type-Specific)

### 8.1 Tool Input/Output Schemas

For each tool, define complete JSON Schemas:

```json
{
  "tool_name": {
    "input": {
      "$schema": "http://json-schema.org/draft-07/schema#",
      "type": "object",
      "properties": { },
      "required": [],
      "additionalProperties": false
    },
    "output": {
      "success": { },
      "error": { }
    }
  }
}
```

### 8.2 Resource Data Formats

For each resource, define the exact content structure:
- Text resources: line format, encoding, maximum size
- Binary resources: format specification, maximum size, MIME type
- Structured resources: JSON/YAML schema with examples

### 8.3 Server State (if stateful)

```yaml
state:
  storage: "{in-memory | file | database}"
  schema:
    session:
      fields:
        - name: "{field}"
          type: "{type}"
    cache:
      fields:
        - name: "{field}"
          type: "{type}"
          ttl: "{seconds}"
  persistence: "ephemeral | persistent across restarts"
  cleanup: "{when and how stale state is removed}"
```

### 8.4 Configuration Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "setting_name": {
      "type": "string",
      "description": "What this setting controls",
      "default": "default_value",
      "env_var": "MCP_SETTING_NAME"
    }
  }
}
```

---

## Phase 9: Test Specification (Type-Specific)

### 9.1 Tool Invocation Tests

For each tool:

```yaml
- test: "{tool_name} returns correct result for valid input"
  given:
    tool: "{tool_name}"
    input: { param: "valid_value" }
  then:
    status: "success"
    content_type: "text"
    content_contains: "{expected substring or pattern}"
  type: unit

- test: "{tool_name} returns error for invalid input"
  given:
    tool: "{tool_name}"
    input: { param: "invalid_value" }
  then:
    status: "error"
    error_code: "InvalidParams"
    message_contains: "{expected error detail}"
  type: unit
```

### 9.2 Schema Validation Tests

```yaml
- test: "All tool input schemas are valid JSON Schema"
  for_each: "tool in server.tools"
  then: "tool.inputSchema passes JSON Schema Draft-07 meta-validation"
  type: unit

- test: "All tool outputs conform to declared output schema"
  for_each: "tool in server.tools"
  given: "valid input per tool.inputSchema"
  then: "output matches declared output format"
  type: integration
```

### 9.3 Transport Negotiation Tests

```yaml
- test: "Server initializes on {transport_type} transport"
  given: "Server started with {transport_config}"
  then:
    - "Server advertises capabilities"
    - "Client receives tool/resource/prompt lists"
  type: integration

- test: "Server handles client disconnect gracefully"
  given: "Active connection with in-progress tool call"
  when: "Client disconnects"
  then: "Server cleans up resources without crash"
  type: integration
```

### 9.4 Error Handling Tests

```yaml
- test: "Unknown tool name returns MethodNotFound"
  given: { tool: "nonexistent_tool", input: {} }
  then: { error_code: "MethodNotFound" }
  type: unit

- test: "Tool timeout returns Timeout error"
  given: "Tool configured with 1s timeout, execution takes 5s"
  then: { error_code: "Timeout" }
  type: integration
```

### 9.5 Concurrent Invocation Tests

```yaml
- test: "Parallel tool calls execute without interference"
  given: "3 concurrent calls to {tool_name} with different inputs"
  then:
    - "All 3 return correct results"
    - "No result cross-contamination"
  type: integration

- test: "Rate limiting enforced under load"
  given: "Burst of {N} requests exceeding rate limit"
  then:
    - "First {allowed} requests succeed"
    - "Remaining requests return RateLimited error"
  type: integration
```

---

## Phase 10: Sprint Planning (Type-Specific)

### Phase Ordering for MCP Type

```yaml
phases:
  - phase: "Phase 1: Server Scaffold + Transport"
    goal: "Set up project structure, transport layer, and server initialization"
    deliverable: "Server starts, advertises empty capabilities, accepts connections"
    estimated_agent_time: "10-15 minutes"

  - phase: "Phase 2: Tool Definitions"
    goal: "Define all tool schemas (name, description, inputSchema) without implementation"
    deliverable: "tools/list returns all tools with correct schemas"
    depends_on: ["Phase 1"]
    estimated_agent_time: "5-10 minutes"

  - phase: "Phase 3: Tool Implementations"
    goal: "Implement tool execution logic for all defined tools"
    deliverable: "All tools execute correctly with valid input and return expected output"
    depends_on: ["Phase 2"]
    estimated_agent_time: "10-15 minutes per tool (parallelizable across tools)"

  - phase: "Phase 4: Resource Handlers"
    goal: "Implement resource listing and reading (if applicable)"
    deliverable: "resources/list and resources/read work correctly"
    depends_on: ["Phase 1"]
    estimated_agent_time: "10-15 minutes"

  - phase: "Phase 5: Error Handling + Validation"
    goal: "Add input validation, error responses, rate limiting, timeout handling"
    deliverable: "All error paths return correct error codes"
    depends_on: ["Phase 3", "Phase 4"]
    estimated_agent_time: "10-15 minutes"

  - phase: "Phase 6: Integration Tests"
    goal: "End-to-end tests for all tools, resources, error paths"
    deliverable: "All tests pass, including concurrent invocation tests"
    depends_on: ["Phase 5"]
    estimated_agent_time: "10-15 minutes"
```

### Parallel Opportunities

Phase 3 (tool implementations) can be parallelized across tools if tools are independent. Phases 3 and 4 (tools and resources) can run in parallel. All other phases are sequential.

---

## Phase 11: Project Scaffolding (Type-Specific)

### Additional Files Generated

Beyond the universal project structure:

```
1-Projects/{project-name}/
├── specs/
│   ├── tool-definitions.md       # MCP-specific: all tool schemas
│   └── transport.md              # MCP-specific: transport config + protocol
```

### Tool Definitions Spec (specs/tool-definitions.md)

Contains for each tool:
- Name, description
- Complete JSON Schema for input
- Output format with examples
- Error codes and messages
- Side effects
- Idempotency flag
- Estimated execution time

### Transport Spec (specs/transport.md)

Contains:
- Transport type and configuration
- Connection lifecycle (init, ready, shutdown)
- Capability advertisement
- Authentication flow (if applicable)
- Rate limiting configuration
- Concurrency limits
- Client SDK usage examples (how to configure Claude Code `settings.json` to use this server)

### Code Project Structure

```
{project-root}/
├── src/
│   ├── index.ts                  # Server entry point + transport setup
│   ├── tools/
│   │   ├── {tool-name}.ts        # One file per tool
│   │   └── index.ts              # Tool registry
│   ├── resources/                # If applicable
│   │   ├── {resource-handler}.ts
│   │   └── index.ts
│   └── lib/
│       ├── errors.ts             # Error types and codes
│       ├── validation.ts         # Input validation helpers
│       └── types.ts              # Shared type definitions
├── tests/
│   ├── tools/
│   │   └── {tool-name}.test.ts
│   ├── resources/
│   │   └── {resource}.test.ts
│   └── integration/
│       └── server.test.ts
├── package.json
├── tsconfig.json
└── README.md
```
