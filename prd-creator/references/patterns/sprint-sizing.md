# Sprint Sizing — Phase Sizing Guidelines

Used in Phase 10. Guide for sizing sprint phases at 5-15 minutes of agent work.

---

## Size Categories

### Small Phase (5 minutes)

Single-file or single-concern work. Agent reads spec, writes code, runs tests.

**Examples:**
- Create schema/type definition file
- Write a single config file with validation
- Implement one CRUD endpoint (no complex business logic)
- Create a single UI component with props and basic states
- Write seed data / test fixtures
- Set up project configuration (tsconfig, eslint, etc.)
- Add environment variable handling

**Characteristics:**
- Touches 1-2 files
- 1-3 tasks
- No dependencies on uncommitted work
- Verification: single test file or manual check

### Medium Phase (10 minutes)

Multi-file feature with clear boundaries. Agent reads spec, implements across files, writes tests.

**Examples:**
- API endpoint with validation + error handling + tests
- UI form with validation, submission, and error states
- CLI command with argument parsing + help text + basic tests
- Database migration + updated queries + tests
- Integration between two existing components
- Auth flow (login endpoint + token validation + middleware)

**Characteristics:**
- Touches 3-5 files
- 4-6 tasks
- May depend on schema/types from a previous phase
- Verification: test suite passes

### Large Phase (15 minutes — maximum)

Complex multi-file feature. Approaching the size limit for a single phase.

**Examples:**
- Multi-step flow (checkout: cart → shipping → payment → confirmation)
- API endpoint group (CRUD + search + pagination + all tests)
- CLI subcommand tree (3-4 related commands with shared logic)
- Data pipeline stage (source → 2-3 transforms → sink + tests)
- Complex component with 5+ states + interactions + tests

**Characteristics:**
- Touches 5-7 files
- 6-8 tasks
- Has internal sub-dependencies (build component A, then B uses A)
- Verification: comprehensive test suite

---

## Red Flags — Phase Too Large (Split It)

| Signal | Problem | Solution |
|--------|---------|----------|
| Phase touches 8+ files | Too broad | Split by layer (data, logic, UI) or feature |
| Phase has 9+ tasks | Too many work items | Split into 2-3 focused phases |
| Phase requires schema changes AND UI work | Mixed concerns | Schema phase → UI phase |
| Phase has mixed auth + data display | Orthogonal concerns | Auth phase → Display phase |
| Estimated at 20+ minutes | Exceeds ceiling | Split by dependency boundary |
| Phase has internal sub-dependencies | Could be sequential | Extract sub-dependencies as separate phases |
| Agent must read 5+ reference files | Too much context | Split so each phase needs 2-3 references max |
| Phase description uses "and" 3+ times | Multiple goals | One phase per goal |

---

## Splitting Strategies

### Vertical Split (by feature)
```
BEFORE: Phase 3: User Management (create, read, update, delete, search)
AFTER:
  Phase 3A: User CRUD (create, read, update, delete)
  Phase 3B: User Search (search, filter, pagination)
```

### Horizontal Split (by layer)
```
BEFORE: Phase 3: Authentication (schema + logic + UI + tests)
AFTER:
  Phase 3A: Auth Schema (types, validators, database)
  Phase 3B: Auth Logic (endpoints, middleware, token management)
  Phase 3C: Auth UI (login form, registration form, error states)
```

### Sequential Split (by dependency)
```
BEFORE: Phase 3: Dashboard (data fetching + components + layout)
AFTER:
  Phase 3A: Dashboard Data Layer (API client, hooks, types)
  Phase 3B: Dashboard Components (cards, charts, tables)
  Phase 3C: Dashboard Layout (page composition, navigation)
```

---

## Agent Time vs Human Time

| Factor | Agent | Human |
|--------|-------|-------|
| Writing boilerplate code | 5x faster | Slow |
| Following well-specified patterns | 3-5x faster | Normal |
| Debugging ambiguous specs | 0.5x (slower) | 1x |
| Creative design decisions | N/A (can't) | Required |
| Running tests | Same | Same |
| Reading unfamiliar codebase | 2x faster | Slow |

**Key insight:** Agents are fastest when specs are precise. Each minute spent on specification saves 3-5 minutes of agent work by eliminating clarification loops.

**Phase boundary rule:** Every phase end should be a checkpoint — the agent can verify its work is correct before the next phase begins. If verification requires human judgment (visual design, UX feel), mark it as a review gate.

---

## Estimation Checklist

Before finalizing phase size:

- [ ] Count files touched: 1-2 (small), 3-5 (medium), 5-7 (large), 8+ (split)
- [ ] Count tasks: 1-3 (small), 4-6 (medium), 6-8 (large), 9+ (split)
- [ ] Check dependencies: does this phase need output from another incomplete phase?
- [ ] Check verification: can the agent prove this phase is complete? (test suite, assertion)
- [ ] Check scope creep risk: are boundaries clear enough that the agent won't wander?
- [ ] Add 1-2 minutes for verification/testing per phase
