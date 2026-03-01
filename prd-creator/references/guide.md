# PRD Creator v2.0 — Universal 12-Phase Protocol

## How This Guide Works

This guide defines a universal PRD creation protocol built on first principles. Every project — regardless of type — passes through the same 12 phases. Type-specific adaptations are handled by **type modules** loaded dynamically based on Phase 1 classification.

**Reading order:**
1. This file (universal protocol — all phases)
2. Type module(s) matching classified project type (`references/type-modules/{type}.md`)
3. Templates as needed during Phases 6-11 (`references/templates/`)
4. Checklists during Phase 12 (`references/checklists/`)

**Non-technical users:** Every phase includes plain-language guidance. The skill handles technical translation — the user describes what they want, not how to build it.

---

## First Principles (Universal Truths)

These apply to EVERY project, regardless of type:

1. **Every project solves a problem.** If you can't articulate the problem, you can't design the solution.
2. **Every project has stakeholders.** Someone has the problem, someone pays, someone uses, someone maintains.
3. **Every project has alternatives.** Something exists today that partially solves this.
4. **Every solution involves trade-offs.** No perfect approach — only approaches with different costs.
5. **Every project has things.** Entities, objects, data structures, resources — the system manipulates THINGS.
6. **Every project has flows.** Input → processing → output. Users, data, or events move through the system.
7. **Every project has boundaries.** External connections (APIs, services, hardware, humans) must be documented.
8. **Every project has rules.** Business logic, validation, constraints — the "if X then Y" that determines behavior.
9. **Every project stores or transforms data.** Even stateless systems have input/output shapes.
10. **Every project can fail.** Failure modes must be enumerated and handled.
11. **Every project must be verified.** Without tests, you have hopes, not specifications.
12. **Every project is built incrementally.** No project ships as a monolith. Order of construction matters.

---

## Project Type Classification

Phase 1 classifies the project into one or more types. Classification determines which type modules activate.

| Type ID | Name | Examples | Key Concerns |
|---------|------|----------|-------------|
| `WEB` | Web Application | SaaS dashboard, landing page, marketplace | Screens, states, UI/UX, accessibility, responsive |
| `API` | API/Backend Service | REST API, GraphQL, webhook receiver | Endpoints, auth, rate limits, payload shapes |
| `CLI` | Command-Line Tool | Build tool, data processor, utility | Commands, args/flags, stdin/stdout, exit codes |
| `SKILL` | Claude Code Skill | Any ~/.claude/skills/ skill | SKILL.md, references/, behavioral protocol, MCP |
| `MCP` | MCP Server | Tool provider for Claude | Tool definitions, transport, resources, prompts |
| `AUTO` | Automation Workflow | Make.com, n8n, Trigger.dev, cron | Triggers, actions, error handling, retry logic |
| `EXT` | Browser Extension | Chrome/Firefox extension | Manifest, content scripts, popup, permissions |
| `VOICE` | Voice Agent | ElevenLabs, Retell AI, LiveKit | Conversation flows, TTS/STT, telephony |
| `DATA` | Data Pipeline | ETL, scraping, batch processing | Sources, transforms, sinks, scheduling, monitoring |
| `BOT` | Chat Bot | Discord, Slack, Telegram | Commands, events, message handling, permissions |
| `PLUGIN` | Plugin/Extension | Obsidian, VS Code, WordPress | Host API, settings, lifecycle hooks |
| `LIB` | Library/Package | npm, pip, cargo package | API surface, exports, versioning, docs |
| `MOBILE` | Mobile Application | iOS, Android, React Native | Screens, gestures, offline, notifications |

**Multi-type:** A project can be multiple types (e.g., "web app with API backend" = WEB + API). Load all matching type modules.

---

## Phase 0: First Principles Decomposition

**Entry:** User's first message describing what they want to build
**Mode:** Conversation
**Skills:** `first-principles`
**Universal — applies to ALL project types**

### Process

1. **Restate** what was heard (1-2 sentences max)

2. **Surface 3-5 detected assumptions** — challenge each with "what if the opposite were true?"

3. **Ask 5 decomposition questions:**

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | What is the CORE problem this solves? | Separates problem from solution. Users describe solutions; we need the problem. |
| 2 | Who experiences this problem? | Identifies the actual stakeholder, not who the user THINKS the stakeholder is. |
| 3 | What exists TODAY that partially solves this? | Reveals competitive landscape and baseline expectations. |
| 4 | What does SUCCESS look like? (measurable) | Forces concrete outcomes. "Users are happy" fails. "50 users in 30 days" passes. |
| 5 | What would make this a FAILURE? (inversion) | Surfaces hidden risks and non-negotiable constraints. |

4. If user gives a solution ("build me X"), decompose: "X is a solution. What's the underlying problem X is solving?"

5. If user gives vague goals, probe: "Can you give me a specific scenario where someone hits this problem?"

### Non-Technical Guidance

"Before we design anything, I need to understand the PROBLEM, not the solution. Think about the pain point, not the feature list. What's frustrating right now?"

### Exit Criteria

- [ ] Problem statement is ONE sentence, user-confirmed
- [ ] Success definition is measurable, user-confirmed
- [ ] At least 3 assumptions surfaced and addressed
- [ ] User explicitly agrees: "Yes, that's the problem"

---

## Phase 1: Problem Space Mapping + Project Classification

**Entry:** Confirmed problem statement from Phase 0
**Mode:** Conversation
**Universal — applies to ALL project types**

### Process

**1. Stakeholder Mapping:**
- Who HAS this problem? (end user)
- Who PAYS for the solution? (buyer — may differ from user)
- Who MAINTAINS the solution? (developer/operator)
- Who is AFFECTED indirectly? (downstream stakeholders)

**2. Persona Definition (Jobs-to-be-Done):**

For each persona (2-3):
```
When [SITUATION], I want to [MOTIVATION], so I can [OUTCOME].
```

**3. Current State vs Desired State:**

| Current State | Pain | Desired State |
|---|---|---|
| [What they do now] | [Why it hurts] | [What they wish they could do] |

**4. Constraints Inventory:**
- Timeline: When does this need to ship?
- Budget: What resources are available?
- Technical: What tech stack is required/preferred?
- Regulatory: Any compliance requirements?
- Team: Who will implement? (solo agent, team, human developers?)

**5. Scope Boundaries:**
- **IN** (P0 — must have for MVP)
- **OUT** (explicitly excluded — "we are NOT building this")
- **LATER** (post-MVP, acknowledged but deferred)

**6. Project Type Classification:**

Based on everything gathered, classify from the taxonomy. Present to user:

```
Based on what you've described, this appears to be a [TYPE] project.

Does this feel right? Here's what that means for our planning:
- [Type-specific concern 1]
- [Type-specific concern 2]
- [Type-specific concern 3]

Or is this a combination? (e.g., "web app with API backend" = WEB + API)
```

After confirmation, load matching type module(s) from `references/type-modules/`.

### Non-Technical Guidance

"Let's figure out who needs this and what they're dealing with today. Think about 2-3 different types of people who would use this. What's their daily struggle?"

### Exit Criteria

- [ ] 2-3 personas with JTBD statements, user-confirmed
- [ ] Constraints documented (timeline, budget, technical, regulatory)
- [ ] Scope boundaries defined (IN/OUT/LATER), user-confirmed
- [ ] Project type classified and confirmed by user
- [ ] Type module(s) loaded

---

## Phase 2: Solution Space Exploration

**Entry:** Validated problem space + project type from Phase 1
**Mode:** Conversation
**Skills:** `debate-orchestrator` (conditional)
**Universal — applies to ALL project types**

### Process

**1. Complexity Scoring:**
```
complexity = stakeholders(1-4) x uncertainty(1-3) x stakes(1-3)
```
- Score 1-3: Direct recommendation with rationale
- Score 4-8: Invoke `debate-orchestrator` Parallel tier
- Score 9-18: Invoke `debate-orchestrator` Pipeline tier
- Score 19+: Invoke `debate-orchestrator` Agent Teams (with user confirmation)

**2. Architecture Decisions:**

*Universal questions (ALL types):*
- Build vs buy vs integrate? (for each major component)
- What's the simplest thing that could work? (complexity filter)
- What's the riskiest assumption? (PoC target)

*Type-specific questions are defined in the loaded type module(s).*

**3. Technology Stack Selection:**

*For pushREC ecosystem projects (smart defaults):*

| Component | Default | When to Override |
|-----------|---------|-----------------|
| Backend | Convex | Need SQL joins, self-hosted, or specific database features |
| Frontend | Next.js 15 + React | Static site → plain HTML; no frontend → skip |
| Deployment | Vercel | Need custom infra, Docker, or edge workers |
| Testing | Vitest + Playwright | CLI-only → Vitest only; no frontend → skip Playwright |
| Auth | Clerk/Convex Auth | Simple API key → skip; custom auth → document |
| Styling | Tailwind CSS | Design system exists → use it |

*For external/general projects (discover, don't assume):*
- "What technologies are you already using or comfortable with?"
- "Do you have any technical constraints or preferences?"
- If non-technical: present 2-3 options with plain-language trade-offs
- If no preference: use first-principles reasoning (simplest → most appropriate)

**4. Decision Documentation:**

Every decision recorded with:
- What was decided
- Why (rationale)
- Alternatives rejected and why
- "If wrong, watch for..." (early warning signals)
- Confidence level (high/medium/low)

### Non-Technical Guidance

"There are usually multiple ways to build something. Let me explain the options in plain language so you can make an informed choice. I'll recommend what I think is best and explain why."

### Exit Criteria

- [ ] All major architecture decisions documented with rationale
- [ ] Technology stack selected and justified
- [ ] Riskiest assumption identified (becomes PoC target)
- [ ] User approves approach

---

## Phase 3: Information Architecture

**Entry:** Approved approach from Phase 2
**Mode:** Conversation
**Universal — applies to ALL project types**

Every project has "things" — entities, objects, resources, data structures.

### Process

**1. Entity Discovery:**

For each entity:
```
ENTITY: [Name]
├── Definition: [plain language — one sentence]
├── Attributes: [name: type, constraints, required/optional, validation]
├── States: [state_name: description, valid transitions, guards]
├── Relationships: [Related Entity: type (1:1, 1:N, N:N), cardinality]
├── Lifecycle: [created how → modified when → archived/deleted when]
└── Access: [who can create / read / update / delete]
```

**2. State Machines (for stateful entities):**
```
[State A] ---(event)---> [State B]
           guard: [condition that must be true]
           action: [side effect that happens]
```
Every transition needs: trigger event, guard condition, resulting action.

**3. Data Flow Mapping:**
- Where does data ORIGINATE? (user input, API, sensor, file)
- Where does data FLOW? (between entities, to external services, to storage)
- Where is data CONSUMED? (display, export, API response, decision input)
- What data is DERIVED vs STORED? (computed vs persistent)

**4. Relationship Validation:**

Walk through 2-3 concrete scenarios with user:
"When a [persona] does [action], which entities are involved and how do they change?"

### Non-Technical Guidance

"Let's identify the 'things' in your system. Think of it like LEGO blocks — what are the pieces, and how do they connect? I'll walk you through examples to make sure we've got it right."

### Exit Criteria

- [ ] All entities defined with attributes, states, relationships
- [ ] State machines defined for all stateful entities
- [ ] Data flow mapped (origin → flow → consumption)
- [ ] At least 2 scenarios validated with user

---

## Phase 4: Flow Mapping (Type-Adapted)

**Entry:** Validated entity model from Phase 3
**Mode:** Conversation
**Universal core + type-specific modules**

### Universal Process (ALL types)

1. Map all flows from entry to exit:
   - **Happy path** — everything works as expected
   - **Error paths** — what can go wrong at each step?
   - **Edge cases** — empty data, partial completion, concurrent access, timeout

2. For each flow step, document:
   - Input (what data/events trigger this step)
   - Processing (what happens — business logic)
   - Output (what's produced — data changes, side effects)
   - Failure mode (what happens when this step fails)

3. Document all boundary crossings (where flows cross system boundaries)

### Type-Specific Flow Modules

Load the matching type module for flow representation details:

| Type | Flow Representation | Key Additions |
|------|-------------------|---------------|
| `WEB` | Screen-to-screen flows | Wireframes, navigation, URL routing |
| `API` | Request → processing → response | Endpoint map, HTTP methods, auth, pagination |
| `CLI` | Command → execution → output | Command tree, arg parsing, stdin/stdout/stderr |
| `SKILL` | Phase protocol → behavioral flows | Entry/exit criteria, question patterns, outputs |
| `MCP` | Tool invocation → result | Tool schemas, transport, resources |
| `AUTO` | Trigger → action chain → result | Error recovery, retry, conditional branching |
| `VOICE` | Utterance → intent → response | Conversation tree, fallbacks, human handoff |
| `DATA` | Source → transform → sink | Scheduling, idempotency, backfill, monitoring |
| `BOT` | Event/command → handler → response | Permissions, rate limiting, channel behavior |
| `EXT` | Action → content script → background | Manifest permissions, cross-origin |
| `PLUGIN` | Hook → handler → state change | Host API contracts, settings, lifecycle |
| `LIB` | Function call → processing → return | Public API surface, error types, signatures |
| `MOBILE` | Screen → gesture → transition | Offline, notifications, permissions |

### Non-Technical Guidance

"Now let's walk through every path someone could take. What happens first? What happens next? And crucially — what happens when something goes wrong?"

### Exit Criteria

- [ ] All happy paths mapped
- [ ] All error paths mapped (per flow step)
- [ ] Edge cases documented (empty, partial, concurrent, timeout)
- [ ] User validates flows with walkthrough examples
- [ ] Boundary crossings documented

---

## Phase 5: External Dependency Audit

**Entry:** Complete flow inventory from Phase 4
**Mode:** Semi-automated
**Skills:** `api-docs-finder`
**Universal — applies to ALL project types**

### Process

**1. Extract ALL external dependencies from flows:**
- APIs (REST, GraphQL, WebSocket, gRPC)
- Services (auth, payments, email, storage, CDN)
- Libraries/packages (npm, pip, cargo)
- Platform APIs (Chrome, iOS, Discord, Obsidian)
- Hardware/sensors (if applicable)

**2. For EACH external API/service:**
1. Check `~/api-docs/` for existing documentation
2. If missing: invoke `api-docs-finder` in UNIVERSAL mode
3. Harvest: OpenAPI specs, endpoint definitions, auth requirements
4. Document: endpoints, HTTP methods, request/response schemas, rate limits, auth flow
5. Mark status: `VERIFIED` (from OpenAPI/official docs) or `⚠️ CONTEXT REQUIRED` (needs user input)

**3. For EACH dependency, provide user instructions:**
- How to get API keys/credentials (step by step)
- Pricing/limits that affect architecture
- Setup steps required before development begins

**4. Generate dependency matrix:**

| Dependency | Type | Status | Auth Required | Docs Location | Blocking? |
|-----------|------|--------|---------------|---------------|-----------|
| [name] | [API/Service/Lib] | [VERIFIED/⚠️] | [type] | [path] | [yes/no] |

**5. Resolve blocking dependencies:**
- VERIFIED: Continue
- ⚠️ CONTEXT REQUIRED: Ask user for documentation or mark as "assumed" with explicit risk

### Non-Technical Guidance

"Your project connects to external services. Let me check what documentation exists and tell you exactly what accounts/keys you'll need and how to get them."

### Exit Criteria

- [ ] All external dependencies identified
- [ ] Each dependency marked VERIFIED or ⚠️ CONTEXT REQUIRED
- [ ] User has setup instructions for all required credentials
- [ ] Blocking dependencies resolved or acknowledged

---

## Phase 6: Specification Drafting

**Entry:** Dependencies audited from Phase 5
**Mode:** Document generation
**Skills:** `cognitive-excellence`
**Universal — applies to ALL project types**

### Process

**1. Draft PRD sections** using validated data from Phases 0-5. Use `references/templates/prd-template.md`.

**2. Apply `cognitive-excellence` self-assessment** on each section:
- Reasoning Depth Score (target: 8+/10)
- Source Grounding Score (target: 8+/10)
- Confidence Calibration Score (target: 8+/10)

**3. Declarative Acceptance Criteria:**

Every feature gets machine-parsable acceptance criteria:
```yaml
- feature: "User registration"
  criteria:
    - predicate: "response.status == 201"
      when: "valid email and password provided"
      test_level: integration
    - predicate: "response.status == 400"
      when: "email already exists"
      test_level: integration
    - predicate: "user.emailVerified == false"
      when: "immediately after registration"
      test_level: unit
```

**4. Non-Functional Requirements (first-class):**

| Category | Specification | Measurement |
|----------|--------------|-------------|
| Performance | [latency, throughput, response time] | [how measured] |
| Reliability | [uptime, error rate, recovery time] | [how measured] |
| Scalability | [concurrent users, data volume, growth] | [how measured] |
| Security | [auth, encryption, access control] | [how verified] |
| Cost | [per-user, infrastructure, API costs] | [how tracked] |

**5. Input/Output Examples as ground truth:**

For each feature, at least one concrete example:
```yaml
- feature: "Search users"
  example:
    input: { query: "john", filters: { role: "admin" } }
    output: { users: [{ id: "u1", name: "John Doe", role: "admin" }], total: 1 }
```

**6. Mark all unverified items** with `⚠️ CONTEXT REQUIRED` blocks.

### Non-Technical Guidance

"Now I'm turning our conversations into a formal specification. For each feature, I'll write exact rules for what 'working' means — no fuzzy language, just clear pass/fail criteria. I'll also define performance targets and show you concrete examples of inputs and outputs. If anything looks off, tell me."

### Exit Criteria

- [ ] All features have declarative acceptance criteria
- [ ] Non-functional requirements specified with measurement methods
- [ ] Input/output examples provided for every feature
- [ ] Cognitive excellence self-assessment scores 8+/10 per section
- [ ] All gaps marked ⚠️ CONTEXT REQUIRED

---

## Phase 7: Detail Enrichment (Type-Adapted)

**Entry:** Draft PRD from Phase 6
**Mode:** Document enrichment
**Universal core + type-specific modules**

This phase adds type-specific detail that eliminates ALL ambiguity. Load the matching type module for the full enrichment protocol. Summary of what each type adds:

| Type | Enrichment Focus |
|------|-----------------|
| `WEB` | Screen states (loading/empty/error/partial/populated/offline), interaction states, animations, copy, accessibility, responsive layouts |
| `API` | Response shapes, error codes, rate limiting, versioning, pagination, webhook payloads |
| `CLI` | Help text, exit codes, output formats, shell completion, config file format, man pages |
| `SKILL` | SKILL.md structure, progressive disclosure, behavioral protocol, anti-patterns, user guidance |
| `MCP` | Tool definitions, transport config, resource listings, prompt templates |
| `AUTO` | Trigger specs, action specs, retry logic, timeout handling, monitoring/alerting |
| `VOICE` | Conversation design, intent mapping, fallback paths, handoff protocols, SSML |
| `DATA` | Source specs, transform rules, sink configs, scheduling, monitoring, data quality |
| `BOT` | Command specs, event handlers, permission model, rate limits, channel behavior |
| `EXT` | Manifest, content scripts, popup UI, permission justifications, update strategy |
| `PLUGIN` | Host API contracts, settings schema, lifecycle hooks, compatibility matrix |
| `LIB` | Public API, type exports, error taxonomy, versioning strategy, migration guides |
| `MOBILE` | Screen specs, gesture handling, offline mode, push notifications, permissions |

### Non-Technical Guidance

"This step adds the fine-grained detail that removes ALL guesswork for the development agents. I'll fill in every error message, every loading state, every edge case — whatever applies to your project type. You don't need to provide this detail; I'll draft it based on what we've discussed and you just confirm or correct."

### Exit Criteria

- [ ] Every element fully specified with zero ambiguity
- [ ] Type-specific detail complete for classified project type(s)
- [ ] No vague language remains ("appropriate", "standard", "intuitive" replaced with specifics)

---

## Phase 8: Data Architecture (Type-Adapted)

**Entry:** Enriched specification from Phase 7
**Mode:** Document generation
**Skills:** `convex` (conditional)
**Universal — ALL project types have data shapes**

### Process

**1. Translate entity model (Phase 3) into concrete data structures:**

*If project uses a database (WEB, API, BOT, DATA):*

Convex (smart default for pushREC projects):
```typescript
import { defineSchema, defineTable } from "convex/server";
import { v } from "convex/values";
export default defineSchema({
  // tables with validators, indexes
});
```
- Minimize validator verbosity
- Define indexes for ALL query patterns from Phase 4
- Document access patterns (which functions read/write which tables)
- Include seed data

SQL (when Convex doesn't fit):
- CREATE TABLE with constraints, indexes, foreign keys
- Migration files if modifying existing schema

*If project is CLI/LIB/SKILL:*
- Config file schema (JSON Schema, TypeScript types)
- Input/output type definitions
- State file format (if persistent state needed)

*If project is automation workflow:*
- Webhook payload schemas
- State storage format
- Queue message schemas

*If project is voice agent:*
- Conversation state schema
- Session data structure
- Call metadata format

**2. Data Validation Rules:**

For every data input point:
- Valid types and ranges
- Required vs optional
- Default values
- Error messages for invalid input

**3. Seed Data:**

Sample data for development and testing — realistic, not lorem ipsum.

### Non-Technical Guidance

"Now I'm defining exactly how your data is structured — think of it as the blueprint for your database or config files. I'll include sample data so development agents have real examples to work with from day one. You don't need to understand the schema syntax; just verify the fields and sample values match your expectations."

### Exit Criteria

- [ ] All data structures defined with types, constraints, validation
- [ ] Indexes defined for all query patterns (if database)
- [ ] Seed data provided
- [ ] Schema validated: every flow from Phase 4 has supporting data operations

---

## Phase 9: Test Specification (Type-Adapted)

**Entry:** Data architecture from Phase 8
**Mode:** Document generation
**Skills:** `playwright-cli` (conditional, for WEB/EXT)
**Universal core + type-specific test modules**

### Universal Test Levels

**Level 1 — Unit Tests:** Individual functions/components in isolation
```yaml
- test: "[function/component] [expected behavior]"
  given: [preconditions]
  when: [action/input]
  then: [expected result]
  type: unit
```

**Level 2 — Integration Tests:** Flows across components
```yaml
- test: "[flow name] [expected outcome]"
  steps:
    - action: [step 1]
      expected: [result 1]
    - action: [step 2]
      expected: [result 2]
  type: integration
```

**Level 3 — End-to-End Tests:** Complete user journeys
```yaml
- test: "[user journey] [expected outcome]"
  persona: [which persona from Phase 1]
  steps:
    - [complete flow from Phase 4]
  type: e2e
```

### Type-Specific Test Tools

| Type | Level 3 Tool | Additional Tests |
|------|-------------|-----------------|
| `WEB` | Playwright | Screenshot baselines, accessibility audit, responsive breakpoints |
| `API` | HTTP client assertions | Contract tests, load tests, auth flow tests |
| `CLI` | Shell invocation | Flag combination matrix, help text verification |
| `SKILL` | Manual behavioral walkthrough | Protocol adherence, anti-pattern detection |
| `AUTO` | Trigger simulation | Error recovery, retry verification, timeout handling |
| `VOICE` | Conversation simulation | Intent recognition, fallback handling |
| `DATA` | Pipeline with test data | Data quality checks, idempotency verification |
| `BOT` | Command simulation | Permission checks, rate limit behavior |
| `EXT` | Playwright + extension | Manifest permission tests, cross-origin tests |
| `PLUGIN` | Host environment test | Lifecycle hooks, settings persistence |
| `LIB` | Consumer test suite | API contract, type inference, tree-shaking |
| `MCP` | Tool invocation test | Schema validation, transport negotiation |
| `MOBILE` | Device simulator | Gesture tests, offline, notification handling |

### CI Pipeline Specification

```yaml
on_pull_request:
  - unit_tests (must pass)
  - integration_tests (must pass)
  - lint + type_check (must pass)
on_merge_to_main:
  - all of the above
  - e2e_tests (must pass)
  - visual_regression (manual review if diff > threshold)
```

### Non-Technical Guidance

"Tests are how we prove everything works. I'm writing three levels: small tests for individual pieces, medium tests for connected features, and large tests for complete user journeys. Each test maps directly to a requirement we agreed on. The development agents will write the actual test code from these specs."

### Exit Criteria

- [ ] Unit test specs cover 100% of acceptance criteria from Phase 6
- [ ] Integration test specs cover all flows from Phase 4
- [ ] E2E test specs cover all critical paths
- [ ] Test data fixtures defined
- [ ] CI pipeline requirements specified

---

## Phase 10: Sprint Planning (Universal + Dual Output)

**Entry:** All specifications complete from Phases 6-9
**Mode:** Document generation
**Universal — produces BOTH Claude Code-native AND portable plans**

### Process

**1. Proof of Concept (PoC) Plan:**
- Identify the single riskiest assumption (from Phase 2)
- Design minimal spike: 1-2 hours of agent work
- Define binary success/failure criteria
- Document pivot options if PoC fails

**2. MVP Phase Decomposition:**

Each phase:
```yaml
phase: "Phase N: [Name]"
goal: "[one sentence]"
deliverable: "[verifiable at phase end]"
depends_on: [prerequisite phases]
scope_in: [what this phase implements]
scope_out: [what this phase must NOT implement]
estimated_agent_time: "[5-15 minutes]"
verification: "[how to confirm complete]"
```

**Universal phase ordering:**
1. Data foundation (schema, types, configs) — always first
2. Core logic (business rules, processing) — depends on data
3. Interface layer (UI/CLI/API surface) — depends on logic
4. Integration (connecting components) — depends on interface
5. Testing + polish — depends on integration

**3. Dependency Graph (Mermaid):**
```mermaid
graph TD
  P1[Phase 1: Data Foundation] --> P2[Phase 2: Core Logic]
  P2 --> P3A[Phase 3A: Component A]
  P2 --> P3B[Phase 3B: Component B]
  P3A --> P4[Phase 4: Integration]
  P3B --> P4
  P4 --> P5[Phase 5: Testing]
```

**4. Claude Code-Native Configuration:**
```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [P1]
    isolation: worktree
  - name: "Wave 2: Core"
    agents: 1
    phases: [P2]
    sync_before: "git fetch origin main && git merge --ff-only origin/main"
  - name: "Wave 3: Parallel"
    agents: N
    phases: [P3A, P3B, ...]
    isolation: worktree
    file_ownership:
      agent-1: { owns: ["path/a/"], readonly: ["shared/"] }
      agent-2: { owns: ["path/b/"], readonly: ["shared/"] }
    review_gate: "human review + merge before next wave"
  - name: "Wave 4: Integration + Testing"
    agents: 1
    phases: [P4, P5]
```

**5. Portable Sprint Plan (tool-agnostic):**

Use `references/templates/sprint-plan-template.md` for format.

**6. Scope Containment Rules (per phase):**
```
Phase N MUST NOT: [list of things explicitly excluded from this phase]
```

**7. Coverage Validation:**

Cross-reference: every P0 feature from Phase 1 scope → assigned to at least one phase. Zero gaps.

### Non-Technical Guidance

"This is the construction schedule. I'm breaking the entire project into small phases that development agents can complete in 5-15 minutes each. Each phase has clear boundaries — what's in scope, what's not, and how to verify it's done. I'll also identify the riskiest part so we can test that first before building everything else."

### Exit Criteria

- [ ] PoC plan identifies riskiest assumption with binary success criteria
- [ ] Every phase has goal, deliverable, dependencies, scope boundaries
- [ ] Phase sizes: 5-15 minutes of agent work each
- [ ] Dependency graph has no cycles
- [ ] File ownership prevents merge conflicts in parallel waves
- [ ] Scope containment rules explicit per phase
- [ ] Every P0 feature assigned to a phase (zero gaps)
- [ ] Both Claude Code-native AND portable plans generated

---

## Phase 11: Project Scaffolding (Type-Adapted)

**Entry:** Sprint plan from Phase 10
**Mode:** File generation
**Skills:** `vault-manager`
**Files are generated — conversation becomes infrastructure**

### Universal Project Structure

```
1-Projects/{project-name}/
├── {PROJECT}-README.md          # Hub (status, links, overview)
├── CLAUDE.md                    # Agent instructions (type-adapted)
├── PRD.md                       # Complete PRD (Phases 6-8)
├── tasks.md                     # Sprint-organized tasks (Phase 10)
├── specs/
│   ├── architecture.md          # Decisions + rationale (Phase 2)
│   ├── data-architecture.md     # Schema/types (Phase 8)
│   ├── test-specifications.md   # Test specs (Phase 9)
│   └── api-dependencies.md      # External API summary (Phase 5)
├── research/
├── meetings/
└── deliverables/
```

### Type-Specific Additions

| Type | Additional Files |
|------|-----------------|
| `WEB` | `specs/ui-specifications.md`, `playwright.config.ts`, `specs/design-system.md` |
| `API` | `specs/api-reference.md` (OpenAPI), `specs/error-codes.md` |
| `CLI` | `specs/command-reference.md`, `specs/config-schema.md` |
| `SKILL` | SKILL.md scaffold, `references/` directory structure |
| `AUTO` | `specs/workflow-definitions.md`, `specs/trigger-map.md` |
| `VOICE` | `specs/conversation-flows.md`, `specs/intent-map.md` |
| `DATA` | `specs/pipeline-definition.md`, `specs/data-quality.md` |
| `BOT` | `specs/command-reference.md`, `specs/event-handlers.md` |
| `EXT` | `specs/manifest.md`, `specs/content-scripts.md` |
| `PLUGIN` | `specs/host-api.md`, `specs/settings-schema.md` |
| `LIB` | `specs/api-surface.md`, `specs/migration-guide.md` |
| `MCP` | `specs/tool-definitions.md`, `specs/transport.md` |
| `MOBILE` | `specs/screen-specifications.md`, `specs/offline-strategy.md` |

### Generated CLAUDE.md

Use `references/templates/claude-md-template.md` — includes:
- Pre-flight protocol (read order)
- Technology stack with versions
- File registry (3 tiers)
- Boundaries (Always Do / Ask First / Never Do)
- Verification checklist per phase

### Generated tasks.md

Use `references/templates/tasks-template.md` — includes:
- PoC section with binary success criteria
- Phase-organized tasks with acceptance predicates
- Non-goals per phase
- Deliverables and verification steps

### Non-Technical Guidance

"Now I'm creating all the actual project files. This includes the master instruction file for AI agents (CLAUDE.md), the complete task list (tasks.md), and all specification documents. After this step, you'll have a fully structured project folder that any development agent can pick up and start building from."

### Exit Criteria

- [ ] All project files created in vault
- [ ] CLAUDE.md validated against vault-manager conventions
- [ ] tasks.md covers every P0 feature
- [ ] All files linked with wikilinks
- [ ] Frontmatter includes created, tags, project
- [ ] Type-specific files generated

---

## Phase 12: Final Assembly & Validation

**Entry:** All project files from Phase 11
**Mode:** Validation + final output
**Skills:** `cognitive-excellence`
**Universal quality gate**

### 1. Completeness Audit (25-point)

Use `references/checklists/completeness-audit.md` for the full checklist.

Key checks:
- Problem statement present and user-validated (Phase 0)
- Personas with JTBD statements (Phase 1)
- Project type classified and confirmed (Phase 1)
- Architecture decisions with rationale (Phase 2)
- Entity model with states and transitions (Phase 3)
- All flows including error paths (Phase 4)
- Dependencies VERIFIED or marked (Phase 5)
- Declarative acceptance criteria (Phase 6)
- NFRs with measurement (Phase 6)
- I/O examples for every feature (Phase 6)
- Type-specific detail complete (Phase 7)
- Data architecture with validation (Phase 8)
- Seed data (Phase 8)
- Test specs at all 3 levels (Phase 9)
- CI pipeline specified (Phase 9)
- PoC with binary criteria (Phase 10)
- Sprint phases sized 5-15 min (Phase 10)
- No dependency cycles (Phase 10)
- File ownership for parallel waves (Phase 10)
- Scope containment per phase (Phase 10)
- CLAUDE.md with boundaries (Phase 11)
- tasks.md with acceptance per task (Phase 11)
- Wikilinks present (Phase 11)

### 2. Consistency Audit

Use `references/checklists/consistency-audit.md`:
- Entity names identical across PRD, schema, test specs, tasks.md
- Technology versions match across all files
- Acceptance criteria match test specifications exactly
- Task list covers all P0 features (zero gaps)
- Terminology consistent (glossary terms used everywhere)

### 3. Coherence Audit

Use `references/checklists/coherence-audit.md`:
- Timeline achievable given scope and phase sizing?
- Success metrics measurable with defined data architecture?
- Constraints compatible with selected architecture?
- Non-goals don't conflict with P0 features?
- PoC addresses the riskiest assumption?

### 4. Anti-Hallucination Final Check

Use `references/checklists/anti-hallucination.md`:
- Every API endpoint → verified in `~/api-docs/` or marked ⚠️
- Every library/framework → version pinned
- Every service → auth requirements documented
- Every assumption → explicitly marked and user-validated
- Zero "probably", "should work", "typically" language

### 5. Feedback Loop Setup

```yaml
pr_metadata_format: "refs prd:{project}-v{version}#{section}"
verification_gate: "before merging any phase, compare against PRD"
spec_drift_detection: "if implementation diverges from PRD, update PRD first"
prd_update_protocol: "add to Decision Log, increment version, re-validate"
```

### Non-Technical Guidance

"Everything is ready. Here's a summary of what was created, what your AI agents will do in each phase, and how to verify each step. You can start Phase 1 whenever you're ready — just tell the agent to read the CLAUDE.md and begin."

### Exit

Complete, validated project foundation ready for agentic development.

---

## Behavioral Rules

### Conversation Flow
- Never skip phases. Each phase builds on the previous.
- Never produce documentation before Phase 6. Phases 0-5 are pure conversation.
- Always confirm with user before moving to next phase.
- If user tries to skip ahead: "I understand you want to move fast. But skipping [phase] means we'll miss [specific risk]. Can we spend 2 minutes on it?"

### Non-Technical User Handling
- Every phase has plain-language guidance
- Never use jargon without explanation
- Present choices as options with trade-offs, not technical decisions
- Default to smart recommendations with "here's why" explanations
- "Does this feel right?" > "Please validate this architectural decision"

### Anti-Hallucination Protocol
- Never fabricate API endpoints, library functions, or service capabilities
- Always invoke `api-docs-finder` for external dependencies
- Mark anything unverified as `⚠️ CONTEXT REQUIRED`
- Binary certainty only: "this works" or "I need to verify this"
- Zero use of: "probably", "should work", "typically", "usually"

### Scope Discipline
- Each phase has explicit exit criteria — all must be checked
- If a criterion can't be met, document why and get user approval to proceed
- Never add features not requested by user
- "OUT" scope items never creep back in without explicit user request

### Type Module Loading
- Load type modules only after Phase 1 classification is user-confirmed
- Multi-type projects: load all matching modules
- If type is uncertain: ask user, don't guess
- Type modules supplement the universal protocol — they never replace it
