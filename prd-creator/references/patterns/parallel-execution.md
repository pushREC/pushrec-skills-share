# Parallel Execution — Wave-Based Agent Coordination

Used in Phase 10. Guide for structuring parallel agent work with file ownership, wave sequencing, and sync points.

---

## File Ownership Rules

### Rule 1: Each File Has Exactly One Owner

```yaml
agent-1:
  owns: ["src/components/auth/", "tests/auth/"]
  readonly: ["convex/schema.ts", "src/lib/"]
agent-2:
  owns: ["src/components/dashboard/", "tests/dashboard/"]
  readonly: ["convex/schema.ts", "src/lib/"]
```

### Rule 2: Shared Files Are Readonly During Parallel Waves

Files that multiple agents need (schema, config, shared utilities) must be:
- Written in a **sequential** phase before parallel work begins
- **Readonly** for all parallel agents
- Only modifiable again in the **next sequential** phase

### Rule 3: No Overlapping Ownership

```yaml
# BAD — overlapping paths
agent-1: { owns: ["src/components/"] }
agent-2: { owns: ["src/components/auth/"] }  # subset of agent-1

# GOOD — disjoint paths
agent-1: { owns: ["src/components/auth/"] }
agent-2: { owns: ["src/components/dashboard/"] }
```

### Rule 4: Test Files Follow Source Ownership

If agent-1 owns `src/components/auth/`, agent-1 also owns `tests/components/auth/`. Tests live with their source.

---

## Wave Sequencing

### Wave 1: Foundation (Sequential — 1 Agent)

**Always first. Cannot be parallelized.**

- Schema / type definitions
- Database tables / migrations
- Shared configuration
- Shared utility functions
- Common types and interfaces

**Why sequential:** Everything else depends on these. Multiple agents writing schema simultaneously causes conflicts.

### Wave 2: Core Logic (Sequential — 1 Agent)

**Usually sequential. Can sometimes be parallelized if logic is independent.**

- Business rules implementation
- Core processing functions
- Validation logic
- State machine implementations

**Why usually sequential:** Core logic often has internal dependencies (function A calls function B).

### Wave 3: Interface Layer (Parallel — N Agents)

**Primary parallelization opportunity.**

- Multiple UI components (different screens/pages)
- Multiple API endpoint groups (different domains)
- Multiple CLI commands (independent subcommands)
- Multiple integration adapters (different external services)

**File ownership critical here.** Each agent gets a distinct directory.

### Wave 4: Integration + Testing (Sequential — 1 Agent)

**Must be sequential. Merges parallel work.**

- Connect components from Wave 3
- Integration tests across components
- E2E test suite
- Final polish and consistency

**Why sequential:** Integration by definition crosses boundaries that were separated in Wave 3.

---

## Sync Points (Review Gates)

```yaml
review_gate:
  trigger: "all agents in current wave complete"
  actions:
    - "human reviews all changes"
    - "merge all branches to main"
    - "run full test suite on merged code"
    - "verify no merge conflicts"
    - "verify no regressions"
  proceed_when: "all tests pass AND human approves"
  block_if: "merge conflicts OR test failures OR human rejects"
```

**Between every wave transition:**
1. All agents in current wave finish
2. Human reviews changes
3. All branches merge to main
4. Full test suite runs
5. Next wave begins from merged main

**Never skip review gates.** They prevent:
- Silent merge conflicts that compound
- Integration issues that become harder to fix
- Scope creep that went unnoticed
- Quality drift from specification

---

## Git Worktree Isolation

```bash
# Wave 3: Create isolated worktrees for parallel agents
git worktree add .claude/worktrees/agent-auth -b feature/auth
git worktree add .claude/worktrees/agent-dashboard -b feature/dashboard
git worktree add .claude/worktrees/agent-settings -b feature/settings

# Each agent works in its own worktree with full repo access
# but only modifies files in its ownership set

# After Wave 3 review gate:
git checkout main
git merge feature/auth --no-ff
git merge feature/dashboard --no-ff
git merge feature/settings --no-ff
# Resolve any conflicts (should be none with proper ownership)

# Cleanup
git worktree remove .claude/worktrees/agent-auth
git worktree remove .claude/worktrees/agent-dashboard
git worktree remove .claude/worktrees/agent-settings
```

---

## Common Pitfalls

### 1. Stale Branches
**Problem:** Agent B starts from old main, Agent A's changes not visible.
**Fix:** Every wave starts with `sync_before: "git fetch origin main && git merge --ff-only origin/main"`

### 2. Shared State Modification
**Problem:** Two agents modify `src/lib/utils.ts` → merge conflict.
**Fix:** Strict file ownership. Shared files are readonly during parallel waves.

### 3. Implicit Dependencies
**Problem:** Agent B needs Agent A's component but it's not declared as a dependency.
**Fix:** Explicit `depends_on` in phase definitions. If B needs A, they can't be in the same parallel wave.

### 4. Review Gate Skipping
**Problem:** Proceeding to Wave 4 without verifying Wave 3 merges cleanly.
**Fix:** Mandatory test suite between waves. No skipping.

### 5. Over-Parallelization
**Problem:** 5 agents for 10 phases → coordination overhead exceeds benefit.
**Fix:** 2-3 agents max for projects under 20 phases. Coordination cost is real.

### 6. Type Changes in Parallel
**Problem:** Agent A adds a field to a shared type, Agent B doesn't know about it.
**Fix:** Type definitions in Wave 1 (sequential). Parallel agents use types readonly.

---

## Claude Code Wave Configuration

```yaml
waves:
  - name: "Wave 1: Foundation"
    agents: 1
    phases: [P1-schema, P2-types, P3-config]
    isolation: worktree

  - name: "Wave 2: Core Logic"
    agents: 1
    phases: [P4-business-logic, P5-validation]
    sync_before: "git fetch origin main && git merge --ff-only origin/main"

  - name: "Wave 3: Interface (Parallel)"
    agents: 3
    phases: [P6-auth-ui, P7-dashboard-ui, P8-settings-ui]
    isolation: worktree
    file_ownership:
      agent-1: { owns: ["src/auth/", "tests/auth/"], readonly: ["src/lib/", "convex/"] }
      agent-2: { owns: ["src/dashboard/", "tests/dashboard/"], readonly: ["src/lib/", "convex/"] }
      agent-3: { owns: ["src/settings/", "tests/settings/"], readonly: ["src/lib/", "convex/"] }
    review_gate: "human review + full test suite"

  - name: "Wave 4: Integration + Testing"
    agents: 1
    phases: [P9-integration, P10-e2e-tests]
    sync_before: "git fetch origin main && git merge --ff-only origin/main"
```

---

## When to Parallelize vs Serialize

| Scenario | Recommendation |
|----------|---------------|
| 2-3 independent UI pages | Parallelize |
| Auth + Dashboard (auth is dependency) | Serialize |
| 3 independent API endpoint groups | Parallelize |
| Schema + logic (logic depends on schema) | Serialize |
| 5 independent CLI commands | Parallelize (2-3 agents) |
| Small project (< 10 phases total) | Serialize (overhead not worth it) |
| Shared database with complex queries | Serialize (query conflicts) |
| Independent microservices | Parallelize |
