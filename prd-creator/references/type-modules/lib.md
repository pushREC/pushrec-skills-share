# LIB Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `LIB`. Load alongside the universal protocol in `references/guide.md`. Covers reusable libraries and packages: npm, pip, cargo crates, Go modules, and any code consumed as a dependency.

---

## Phase 2: Architecture Questions (Type-Specific)

1. **Target runtime:** Node.js, browser, both, Deno, Bun? Dual-runtime requires separate entry points.
2. **Module format:** ESM only, CJS only, or dual? UMD for legacy? ESM = tree-shaking. Dual = widest compat.
3. **TypeScript strategy:** Written in TS with generated `.d.ts`? JS with hand-authored types? In-package or `@types/*`?
4. **Bundle strategy:** Pre-bundled or consumer-bundled? Build tool: rollup, tsup, esbuild, unbuild?
5. **Distribution:** npm, JSR, unpkg/esm.sh (CDN), GitHub Packages (private)?
6. **Peer dependencies:** What must the consumer provide? Version ranges? Strict vs loose?
7. **API surface philosophy:** Minimal (few exports, opinionated) vs comprehensive (many exports, flexible)?
8. **Versioning:** Strict semver (type changes = major)? Pre-release channels? Mono-repo versioning?

---

## Phase 4: Flow Mapping (Type-Specific)

### 4.1 Library Initialization Flow

```
Consumer imports → Named | Default | Sub-path
    ▼
Initialization:
├── Pure function (no init): parseInput(data) → result
├── Factory: createClient(config)
│   ├── Validate config → ConfigError if invalid
│   ├── Merge defaults under user config
│   └── Return configured instance
├── Constructor: new Client(config) — same validation
└── Builder: Client.builder().withTimeout(5000).build()
    └── Chainable config → .build() validates → frozen instance
```

### 4.2 Core Function Invocation Flow

```
client.getData({ id: "123" })
├── Input Validation → ValidationError({ field, constraint, received })
├── Pre-Processing → middleware hooks (if registered) → normalize
├── Core Logic → execute operation → wrap errors as typed LibraryError
├── Post-Processing → transform to Result<T> → post-hooks
└── Return: SUCCESS → Result<T> | EXPECTED → typed error | UNEXPECTED → LibraryError(.cause)
```

### 4.3 Plugin/Extension Registration Flow

```
client.use(plugin)
├── Validate interface (name + init required) → PluginError if missing
├── Check duplicates → PluginError if name exists
├── Register hooks: beforeRequest, afterResponse, onError (execute in order)
└── plugin.init(readOnlyContext) → plugin receives config + version
```

### 4.4 Configuration Override Flow (highest → lowest)

```
1. Per-call options:  client.getData({id:"1"}, { timeout: 500 })  — this call only
2. Runtime reconfig:  client.configure({ timeout: 2000 })         — persists
3. Constructor:       createClient({ timeout: 3000 })             — instance lifetime
4. Environment vars:  LIBNAME_TIMEOUT=5000                        — read at init
5. Config file:       .libnamerc.json / package.json key           — read at init
6. Package defaults:  DEFAULT_CONFIG = { timeout: 30000 }         — hardcoded
```

### 4.5 Error Propagation Flow

```
Internal error → catch → classify (map to typed error) → enrich (code, context,
recovery) → plugin onError hooks → throw to consumer
  catch (e) { if (e instanceof NotFoundError) { e.code; e.context; e.cause; } }
```

### Key Flow Patterns

| Pattern | Description | When to Use |
|---------|-------------|------------|
| Builder | Chainable config → `.build()` → frozen instance | Many optional params |
| Factory | `createX(opts)` → instance | Standard initialization |
| Middleware | `.use(handler)` → ordered pipeline | Composable processing |
| Strategy | `provide(impl)` → swappable behavior | Consumer-replaceable algorithms |
| Observer | `.on(event, fn)` → unsubscribe | Event-driven (progress, lifecycle) |
| Result | `Ok(v)` / `Err(e)` → match | Explicit error handling over try/catch |

---

## Phase 7: Detail Enrichment (Type-Specific)

### 7.1 Public API Surface Inventory

Document EVERY export with consumer example:

```typescript
export function createClient(config: Config): Client;
// const client = createClient({ baseUrl: "https://api.example.com" });

export function parseInput<T>(raw: unknown, schema: Schema<T>): T;
// const user = parseInput(rawData, UserSchema);

export class Client {
  getData(params: GetDataParams): Promise<Result<Data>>;
  setData(params: SetDataParams): Promise<Result<void>>;
  use(plugin: Plugin): this;
  destroy(): Promise<void>;
}

export class LibraryError extends Error { /* base */ }
export class ValidationError extends LibraryError { /* invalid input */ }
export class NetworkError extends LibraryError { /* connection failure */ }
export class ConfigError extends LibraryError { /* invalid config */ }
export class NotFoundError extends LibraryError { /* resource missing */ }
export class TimeoutError extends LibraryError { /* timed out */ }

export type { Config, Result, ErrorCode, Plugin, Schema };
export const VERSION: string;
export const DEFAULT_CONFIG: Readonly<Config>;
```

### 7.2 Type Export Strategy

```typescript
interface Result<T> { data: T; metadata: { requestId: string; duration: number; cached: boolean } }
interface PaginatedResult<T> extends Result<T[]> {
  pagination: { cursor: string | null; hasMore: boolean; totalCount: number }
}
type DeepPartial<T> = { [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P] };
// Declaration: generate .d.ts, ship in-package, sub-paths get own .d.ts, test with tsd
```

### 7.3 Error Taxonomy

```typescript
class LibraryError extends Error {
  readonly code: ErrorCode; readonly context: Record<string, unknown>; readonly cause?: Error;
}
class ValidationError extends LibraryError { field: string; constraint: string; }
  // "Validation failed for '{field}': {constraint}" → "Check '{field}'. Expected: {constraint}"
class ConfigError extends LibraryError { setting: string; expected: string; received: string; }
  // "Invalid config for '{setting}'" → "Update '{setting}'. Valid: {expected}"
class NetworkError extends LibraryError { url: string; statusCode?: number; retryable: boolean; }
  // retryable ? "Retry — transient error" : "Check URL and credentials"
class NotFoundError extends LibraryError { resource: string; identifier: string; }
class TimeoutError extends LibraryError { operation: string; timeoutMs: number; }
class RateLimitError extends LibraryError { retryAfterMs: number; }
```

| Code | Class | Retryable | Message Template |
|------|-------|-----------|-----------------|
| `VALIDATION_ERROR` | ValidationError | No | Validation failed for '{field}': {constraint} |
| `CONFIG_ERROR` | ConfigError | No | Invalid config for '{setting}' |
| `NETWORK_ERROR` | NetworkError | Yes | Request to '{url}' failed |
| `NOT_FOUND` | NotFoundError | No | {resource} '{identifier}' not found |
| `TIMEOUT` | TimeoutError | Yes | '{operation}' timed out after {timeoutMs}ms |
| `RATE_LIMITED` | RateLimitError | Yes | Rate limit exceeded. Retry after {retryAfterMs}ms |
| `PLUGIN_ERROR` | PluginError | No | Plugin '{name}' failed during '{hook}' |
| `INTERNAL_ERROR` | LibraryError | No | An unexpected error occurred |

### 7.4 Configuration Specification

```yaml
keys:
  - { key: baseUrl, type: string, required: true, validation: "valid URL" }
  - { key: timeout, type: number, default: 30000, unit: ms, validation: "> 0" }
  - { key: retries, type: number, default: 3, validation: ">= 0, <= 10" }
  - { key: retryDelay, type: number, default: 1000, unit: ms, validation: ">= 100" }
  - { key: logger, type: "Logger | false", default: console }
  - { key: headers, type: "Record<string, string>", default: "{}" }
```

Precedence in action:

```typescript
// defaults.timeout=30000, .libnamerc: timeout=10000, env: LIBNAME_TIMEOUT=5000
createClient({ baseUrl: "..." });                        // timeout: 5000 (env wins)
createClient({ baseUrl: "...", timeout: 3000 });          // timeout: 3000 (constructor wins)
client.configure({ timeout: 2000 });                      // timeout: 2000 (reconfig wins)
client.getData({ id:"1" }, { timeout: 500 });             // THIS call: 500. Next: 2000.
```

### 7.5 Deprecation Strategy

Timeline: announce in minor N → `console.warn` in N+1 (ONCE per process) → remove in next major.

```
v1.4.0 — @deprecated JSDoc + changelog. No runtime warning.
v1.5.0 — First-use warning: "[libname] DEPRECATED: fetchData() removed in v2.0. Use getData()."
         Suppress: LIBNAME_SUPPRESS_DEPRECATION_WARNINGS=1
v2.0.0 — Removed. Throws: "fetchData() removed in v2.0. Use getData()."

Migration entry format:
### fetchData → getData (removed v2.0.0)
// Before: await client.fetchData("123");
// After:  await client.getData({ id: "123" });
Breaking: param changed from positional string to options object.
```

### 7.6 Bundle Analysis

```yaml
budgets:
  - { path: "dist/index.mjs", max_gzipped: "5KB" }
  - { path: "dist/utils.mjs", max_gzipped: "1.2KB" }
  - { import: "{ parseInput }", path: "dist/index.mjs", max_gzipped: "2KB" }
tree_shaking: "Single named import must not pull entire package"
side_effects: 'package.json: "sideEffects": false (list exceptions for polyfills)'
ci: "npx size-limit — fails build if exceeded"
```

### 7.7 Documentation Standards

Every export: JSDoc with `@param`, `@returns`, `@throws`, `@example`, `@since`. README sections: Installation, Quick Start (<10 lines), API Reference, Configuration, Error Handling, TypeScript, Migration. All examples must be runnable with realistic values showing both success and error paths.

---

## Phase 8: Data Architecture (Type-Specific)

### TypeScript Definitions

```typescript
export interface Config {
  baseUrl: string; timeout?: number; retries?: number;
  retryDelay?: number; logger?: Logger | false; headers?: Record<string, string>;
}
export interface Result<T> { data: T; metadata: { requestId: string; duration: number; cached: boolean } }
export type ErrorCode = "VALIDATION_ERROR" | "CONFIG_ERROR" | "NETWORK_ERROR"
  | "NOT_FOUND" | "TIMEOUT" | "RATE_LIMITED" | "PLUGIN_ERROR" | "INTERNAL_ERROR";
export interface Plugin {
  name: string; init(ctx: PluginContext): void | Promise<void>; destroy?(): void | Promise<void>;
  hooks?: { beforeRequest?(p: unknown): unknown; afterResponse?<T>(r: Result<T>): Result<T>; onError?(e: LibraryError): LibraryError | void };
}
```

### JSON Schema for Config

```json
{ "type": "object", "required": ["baseUrl"], "additionalProperties": false,
  "properties": {
    "baseUrl": { "type": "string", "format": "uri" },
    "timeout": { "type": "number", "minimum": 1, "default": 30000 },
    "retries": { "type": "integer", "minimum": 0, "maximum": 10, "default": 3 },
    "retryDelay": { "type": "number", "minimum": 100, "default": 1000 },
    "headers": { "type": "object", "additionalProperties": { "type": "string" } }
  }
}
```

### Package.json Essentials

```json
{ "type": "module", "sideEffects": false, "engines": { "node": ">=18" },
  "exports": {
    ".": { "import": { "types": "./dist/index.d.ts", "default": "./dist/index.mjs" },
           "require": { "types": "./dist/index.d.cts", "default": "./dist/index.cjs" } },
    "./utils": { "import": { "types": "./dist/utils.d.ts", "default": "./dist/utils.mjs" },
                 "require": { "types": "./dist/utils.d.cts", "default": "./dist/utils.cjs" } }
  },
  "files": ["dist"], "peerDependencies": {} }
```

### tsconfig.json

```json
{ "compilerOptions": { "target": "ES2020", "module": "ESNext", "moduleResolution": "bundler",
    "declaration": true, "declarationMap": true, "sourceMap": true, "outDir": "./dist",
    "rootDir": "./src", "strict": true, "isolatedModules": true, "verbatimModuleSyntax": true },
  "include": ["src/**/*.ts"], "exclude": ["src/**/*.test.ts"] }
```

---

## Phase 9: Test Specification (Type-Specific)

### 9.1 Unit Tests — Core Functions (10+ tests)

```typescript
describe("createClient", () => {
  it("creates with required config", () => { expect(createClient({ baseUrl: "https://x.com" })).toBeDefined(); });
  it("merges defaults", () => { expect(createClient({ baseUrl: "https://x.com", timeout: 5000 }).config.retries).toBe(3); });
  it("throws ConfigError for empty baseUrl", () => { expect(() => createClient({ baseUrl: "" })).toThrow(ConfigError); });
  it("throws ConfigError for negative timeout", () => { expect(() => createClient({ baseUrl: "https://x.com", timeout: -1 })).toThrow(ConfigError); });
});
describe("parseInput", () => {
  it("parses valid input", () => { expect(parseInput({ name: "Jane" }, Schema)).toEqual({ name: "Jane" }); });
  it("throws for missing required", () => { expect(() => parseInput({}, Schema)).toThrow(ValidationError); });
  it("error includes field + constraint", () => { try { parseInput({ name: "" }, Schema); } catch(e) { expect(e.field).toBe("name"); } });
  it("strips unknown fields", () => { expect(parseInput({ name: "Jane", x: 1 }, Schema)).not.toHaveProperty("x"); });
  it("throws for null", () => { expect(() => parseInput(null, Schema)).toThrow(ValidationError); });
  it("throws for undefined", () => { expect(() => parseInput(undefined, Schema)).toThrow(ValidationError); });
});
```

### 9.2 Type Inference Tests (tsd)

```typescript
import { expectType, expectError } from "tsd";
expectError(createClient({}));                    // baseUrl required
expectError(createClient({ timeout: 5000 }));     // baseUrl required
const client = createClient({ baseUrl: "https://x.com" });
expectType<Client>(client);
const result = await client.getData({ id: "1" });
expectType<Result<Data>>(result);
expectType<string>(result.metadata.requestId);
try { await client.getData({ id: "x" }); }
catch (e) { if (e instanceof NotFoundError) { expectType<"NOT_FOUND">(e.code); } }
```

### 9.3 Bundle Size Regression

```json
[{ "path": "dist/index.mjs", "limit": "5 KB", "gzip": true },
 { "path": "dist/utils.mjs", "limit": "1.2 KB", "gzip": true },
 { "import": "{ parseInput }", "path": "dist/index.mjs", "limit": "2 KB", "gzip": true }]
```

### 9.4 Backwards Compatibility

```typescript
it("exports all public symbols", async () => {
  const pkg = await import("@scope/package");
  for (const n of ["createClient","parseInput","Client","LibraryError","ValidationError","VERSION"]) expect(pkg).toHaveProperty(n);
});
it("Result shape stable", async () => {
  const r = await createClient({ baseUrl: "https://x.com" }).getData({ id: "1" });
  expect(r).toHaveProperty("data"); expect(r.metadata).toHaveProperty("requestId");
});
it("errors extend LibraryError", () => { expect(new ValidationError("t",{field:"x",constraint:"y"})).toBeInstanceOf(LibraryError); });
```

### 9.5 Peer Dependency Matrix

```yaml
matrix: { node: [18,20,22], react: ["18.0","18.3","19.0"], typescript: ["5.0","5.3","5.6"] }
steps: [install peer@version, npm test, tsc --noEmit]
```

### 9.6 Consumer Integration Tests

```typescript
it("pagination loop", async () => {
  const client = createClient({ baseUrl: "https://x.com" });
  let all: Data[] = [], cursor: string | null = null;
  do { const r = await client.listData({ cursor, limit: 10 }); all.push(...r.data); cursor = r.pagination.cursor; } while (cursor);
  expect(all.length).toBeGreaterThan(0);
});
it("plugin hooks fire in order", async () => {
  const calls: string[] = [];
  createClient({ baseUrl: "https://x.com" }).use({ name: "t", init() { calls.push("init"); },
    hooks: { beforeRequest(p) { calls.push("before"); return p; }, afterResponse(r) { calls.push("after"); return r; } } });
  expect(calls).toContain("init");
});
it("typed error recovery", async () => {
  try { await createClient({ baseUrl: "https://x.com" }).getData({ id: "bad" }); }
  catch (e) { expect(e).toBeInstanceOf(NotFoundError); expect(e.code).toBe("NOT_FOUND"); }
});
```

### 9.7 Tree-Shaking Tests

```typescript
it("unused exports eliminated", async () => {
  const { output } = await (await rollup({ input: "fixtures/import-single.js" })).generate({ format: "esm" });
  expect(output[0].code).toContain("parseInput"); expect(output[0].code).not.toContain("class Client");
});
it("sideEffects false", () => { expect(JSON.parse(readFileSync("package.json","utf-8")).sideEffects).toBe(false); });
```

### 9.8 Error Handling Tests

```typescript
it("ValidationError includes field", () => { const e = new ValidationError("",{field:"email",constraint:"valid"}); expect(e.code).toBe("VALIDATION_ERROR"); expect(e.field).toBe("email"); });
it("cause chain preserved", () => { const o = new Error("fail"); expect(new NetworkError("",{url:"x",cause:o}).cause).toBe(o); });
it("all extend LibraryError", () => { for (const E of [ValidationError,ConfigError,NetworkError,NotFoundError,TimeoutError]) expect(new E("",{})).toBeInstanceOf(LibraryError); });
```

---

## Phase 10: Sprint Planning (Type-Specific)

### Phase Ordering

| # | Phase | Deliverables | Depends On | Time |
|---|-------|-------------|-----------|------|
| 1 | Types + Interfaces | `src/types.ts`, `src/errors.ts` | None | 5 min |
| 2 | Core Functions | `src/core/client.ts`, `src/core/parser.ts` | Phase 1 | 10 min |
| 3 | Error Handling | Error class impls, code registry, validators | Phase 1 | 5 min |
| 4 | Configuration | `src/config.ts` — validation, defaults, overrides | Phase 1 | 5 min |
| 5 | Plugin System | `src/plugins.ts` — registration, hooks, conflicts | 1-3 | 10 min |
| 6 | Documentation | JSDoc all exports, README, typedoc | 1-5 | 5 min |
| 7 | Build + Bundle | tsup, dual ESM/CJS, .d.ts, exports map, size-limit | 1-5 | 5 min |
| 8 | Tests + CI | All test categories, GitHub Actions workflow | All | 10 min |

### Entry/Exit Criteria

| Phase | Entry | Exit |
|-------|-------|------|
| 1 | Architecture answered | Types compile, no `any`, all error codes listed |
| 2 | Types compile | Functions pass smoke tests, factory works |
| 3 | Error types exist | Classes instantiate, instanceof works, cause chains |
| 4 | Config type exists | Precedence works, invalid → ConfigError |
| 5 | Core + errors done | Plugins register, hooks fire, duplicates blocked |
| 6 | All exports final | Every export has JSDoc, README complete, examples run |
| 7 | Source finalized | ESM+CJS+.d.ts built, within budget, tree-shaking works |
| 8 | Build valid | All tests pass, CI green, >90% public API coverage |

### Parallel Waves

```yaml
wave-1: [types, errors]                    # 1 agent
wave-2: [core-functions, config-system]    # 2 agents (parallel, own src/core/ vs src/config.ts)
wave-3: [plugin-system]                    # 1 agent
wave-4: [documentation, build-config]      # 2 agents (parallel, own docs/ vs tsup+pkg)
wave-5: [tests, ci]                        # 1 agent
```

---

## Phase 11: Project Scaffolding (Type-Specific)

### Directory Structure

```
src/
  index.ts          # Public API barrel
  types.ts          # Public types + interfaces
  errors.ts         # Error hierarchy
  config.ts         # Config validation + override resolution
  plugins.ts        # Plugin registration + hooks
  constants.ts      # VERSION, DEFAULT_CONFIG
  core/
    client.ts       # Client class
    parser.ts       # Input parsing
    utils.ts        # Internal (NOT exported)
tests/
  unit/             # client, parser, config, errors, plugins
  integration/      # consumer patterns, plugin interaction
  type-tests/       # index.test-d.ts (tsd assertions)
  fixtures/         # import-single.js, mock-server.ts
dist/               # Generated (.gitignore): .mjs, .cjs, .d.ts, .d.cts
specs/
  api-surface.md    # Every export: signature, params, examples
  error-taxonomy.md # Hierarchy, codes, messages, recovery
  migration-guide.md# Breaking changes per major version
  bundle-config.md  # Build settings, budgets, output formats
.github/workflows/ci.yml
package.json        # exports map, types, sideEffects, engines
tsconfig.json       # Library TS config
tsup.config.ts      # Dual ESM/CJS build
.size-limit.json    # Bundle budgets
vitest.config.ts
README.md / CHANGELOG.md / MIGRATION.md / LICENSE / CLAUDE.md
```

### Generated vs Checked In

| Path | Generated | Checked In | By |
|------|-----------|-----------|-----|
| `dist/`, `coverage/`, `node_modules/` | Yes | No | build/test/npm |
| `docs/` | Yes | Optional | typedoc |
| `src/`, `tests/`, `specs/` | No | Yes | Developer |

### CLAUDE.md Additions

```markdown
### Library Rules
- Every export: JSDoc with @param, @returns, @throws, @example, @since
- Breaking change = major version bump
- New export = consumer-perspective test
- Bundle within .size-limit.json budgets (run npx size-limit pre-PR)
- Zero runtime deps unless justified in specs/bundle-config.md
- Types ship IN package (never @types/*)
- Deprecate before removing (announce → warn → remove, 2 minor versions)
- All errors extend LibraryError with ErrorCode
- sideEffects: false — exceptions listed explicitly
- CI tests min + max peer dependency versions
- Internal utilities (src/core/utils.ts) never exported
```

---

*Type module version: 2.0.0*
*Applies to: npm packages, pip packages, cargo crates, Go modules, any code distributed as a reusable dependency*
