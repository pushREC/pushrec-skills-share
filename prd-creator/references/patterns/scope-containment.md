# Scope Containment — Non-Goal Specification Patterns

Used in Phase 10. Guide for writing per-phase scope containment rules that prevent agent scope creep.

---

## Format

```
Phase N MUST NOT:
- [specific action that is excluded]
- [specific feature that is not in scope]
- [specific file/area that must not be modified]
```

**Every phase gets a MUST NOT list.** No exceptions. If a phase has no constraints, the phase is too vague.

---

## Examples by Phase Type

### Data Foundation Phase

```
Phase 1 (Data Foundation) MUST NOT:
- Implement any UI components or pages
- Add API route handlers or endpoint logic
- Install frontend dependencies (React, Tailwind, etc.)
- Create test files except schema validation tests
- Modify any existing application code
- Add authentication or authorization logic
- Implement business rules or processing logic
```

### Core Logic Phase

```
Phase 2 (Core Logic) MUST NOT:
- Create any UI components or screens
- Modify the database schema (use schema from Phase 1 as-is)
- Add new tables or indexes to the database
- Implement API route handlers (only internal functions)
- Add external API integrations
- Install UI-related dependencies
```

### UI/Interface Phase

```
Phase 3A (Dashboard UI) MUST NOT:
- Modify database schema or queries
- Change authentication logic or middleware
- Implement features assigned to Phase 3B (settings) or 3C (profile)
- Add new API endpoints or modify existing ones
- Install new npm packages without documenting the need
- Modify shared utility functions in src/lib/
```

### Integration Phase

```
Phase 4 (Integration) MUST NOT:
- Add new features not specified in PRD
- Modify individual component internals (only connect them)
- Change API response shapes (consumers already depend on them)
- Add performance optimizations (Phase 5 scope)
- Modify test fixtures (use existing ones from Phase 1)
```

### Testing Phase

```
Phase 5 (Testing + Polish) MUST NOT:
- Add new features or functionality
- Modify business logic (only fix bugs found during testing)
- Change database schema
- Add new API endpoints
- Refactor code unless fixing a test-discovered bug
```

### Auth Phase

```
Phase 2 (Authentication) MUST NOT:
- Create login/signup UI screens (Phase 3 scope)
- Implement social auth providers (post-MVP)
- Add session management UI components
- Implement password reset flow (Phase 3 scope)
- Skip input validation on auth endpoints
```

---

## Anti-Patterns (Bad Scope Containment)

| Bad | Problem | Better |
|-----|---------|--------|
| "Don't do too much" | Vague, unmeasurable | "MUST NOT modify files outside src/auth/" |
| "Stay focused" | No concrete boundary | "MUST NOT implement features from Phase 3" |
| "Only do what's needed" | Circular definition | "MUST NOT add endpoints not in PRD section 8.2" |
| "Don't add unnecessary features" | "Unnecessary" is subjective | "MUST NOT add features not in phase scope_in list" |
| "Keep it simple" | No enforcement mechanism | "MUST NOT add abstractions with only one consumer" |
| "Be careful" | Meaningless instruction | "MUST NOT modify database schema after Phase 1" |

---

## Good Scope Containment Characteristics

### 1. SPECIFIC
Names exact files, features, directories, or actions.
- "MUST NOT modify files in `convex/`" (specific)
- "MUST NOT add new routes" (unclear — which routes?)

### 2. VERIFIABLE
Can be checked with `git diff` or `grep`.
- "MUST NOT add imports from `@/components/settings`" → verify with grep
- "MUST NOT touch the database" → not verifiable (what counts as "touching"?)

### 3. ACTIONABLE
Agent can check before each action: "Am I about to violate a MUST NOT?"
- "MUST NOT create files outside `src/auth/`" → check before every file creation
- "MUST NOT over-engineer" → impossible to check

### 4. COMPLETE
Covers the common scope creep patterns for this phase type:
- Data phase: UI creep, API creep
- UI phase: Schema creep, logic creep
- Testing phase: Feature creep, refactor creep
- Integration phase: Feature creep, optimization creep

---

## The "Check PRD" Rule

If an agent is unsure whether something is in scope:

1. Check the phase's `scope_in` list — is it listed?
2. Check the phase's `scope_out` / MUST NOT list — is it excluded?
3. If not in either list, check `PRD.md` feature list — is it a P0 feature?
4. If still unclear: mark as `⚠️ CONTEXT REQUIRED` and SKIP

**Never guess.** An agent implementing something not in spec wastes more time than skipping it.

---

## Scope Creep Detection Patterns

These phrases from an agent indicate scope creep is happening:

| Agent Says | Translation | Action |
|-----------|-------------|--------|
| "While I'm here, I'll also..." | Scope creep | STOP — check if "also" is in phase scope |
| "This would be better if..." | Gold-plating | STOP — check if improvement is in spec |
| "I noticed a bug in..." | Bug hunting outside scope | LOG IT as a new task, don't fix |
| "Let me refactor this to..." | Refactor creep | STOP — unless refactoring IS the phase goal |
| "I should add error handling for..." | Defensive coding creep | Check if error case is in spec |
| "Let me also add tests for..." | Testing beyond scope | Only test what's in this phase |
| "This component should also support..." | Feature creep | Check PRD — is this P0? |

---

## Enforcement Mechanism

Add to the project's `CLAUDE.md`:

```markdown
## Scope Check Protocol
Before implementing ANYTHING, verify:
1. Is this in my current phase's `scope_in`? → Proceed
2. Is this in my current phase's `MUST NOT`? → STOP
3. Is this in the PRD as a P0 feature? → Check which phase it belongs to
4. None of the above? → Mark ⚠️ CONTEXT REQUIRED, skip it
```
