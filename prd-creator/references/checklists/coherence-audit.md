# Logical Coherence Audit

Run after completeness and consistency audits. Checks whether the specification makes logical sense as a whole -- not just that pieces exist, but that they fit together without contradiction.

---

## 1. Timeline vs Scope Feasibility

Does the planned timeline accommodate the defined scope?

- [ ] **1a. Total agent time fits within stated timeline constraint**
  - How: Sum all phase estimates from tasks.md. Compare against timeline constraint in PRD Section 4.
  - Pass: Total agent time fits within timeline with at least 20% buffer for unexpected issues.
  - Fail: 8 phases at 15 min each = 2 hours agent time, but timeline says "ship in 30 minutes."

- [ ] **1b. Phase count is proportional to P0 feature count**
  - How: Count P0 features. Count phases. Ratio should be roughly 1-3 features per phase.
  - Pass: Phases cover features without overloading any single phase.
  - Fail: 12 P0 features crammed into 3 phases (scope too large per phase).

- [ ] **1c. Parallel phases actually reduce wall-clock time**
  - How: Check if parallel phases have meaningful work that justifies multi-agent overhead.
  - Pass: Each parallel phase has 5+ minutes of independent work.
  - Fail: Parallel phase has 2 minutes of work -- overhead of worktree setup exceeds time savings.

---

## 2. Success Metrics vs Data Architecture

Can we actually measure what we defined as success?

- [ ] **2a. Every success metric has a supporting data collection mechanism**
  - How: For each metric in PRD Section 1 Success Definition, trace to data architecture.
  - Pass: "50 active users in 30 days" -- analytics table or service exists in data architecture to count users.
  - Fail: "NPS score > 40" defined as success but no survey mechanism or NPS data collection in architecture.

- [ ] **2b. Measurement methods are implementable with the chosen tech stack**
  - How: Verify measurement tools/approaches are compatible with the technology stack.
  - Pass: "Server monitoring" metric and the stack includes a monitoring solution or logs.
  - Fail: "Response time monitoring" but no monitoring infrastructure in the architecture.

- [ ] **2c. Metrics have realistic targets given scope**
  - How: Sanity-check metric targets against what the MVP can deliver.
  - Pass: Targets reflect MVP reality, not mature-product aspirations.
  - Fail: "10,000 daily active users" for an MVP with no distribution plan.

---

## 3. Constraints vs Architecture Compatibility

Do architectural choices respect all documented constraints?

- [ ] **3a. Technical constraints are satisfied by technology stack**
  - How: For each technical constraint in PRD Section 4, verify the stack supports it.
  - Pass: Constraint "must run on Vercel" and stack uses Next.js deployed to Vercel.
  - Fail: Constraint "must be self-hosted" but architecture uses Vercel serverless.

- [ ] **3b. Budget constraints are satisfied by chosen services**
  - How: Estimate costs of all external services at expected scale. Compare against budget.
  - Pass: Estimated monthly cost fits within budget constraint.
  - Fail: Architecture uses 3 paid APIs with no free tier, but budget is zero.

- [ ] **3c. Team constraints are satisfied by technology choices**
  - How: If constraint says "solo agent implementation," verify no technology requires specialized human expertise.
  - Pass: All technologies are agent-automatable or well-documented enough for solo development.
  - Fail: Architecture requires Kubernetes but team is a solo developer with no DevOps experience.

- [ ] **3d. Regulatory constraints are addressed in architecture**
  - How: If compliance requirements exist (GDPR, HIPAA, SOC2), verify architecture has supporting mechanisms.
  - Pass: GDPR constraint and architecture includes data deletion endpoints, consent tracking, audit logs.
  - Fail: HIPAA constraint but no encryption at rest, no audit trail, no BAA with cloud provider.

---

## 4. Non-Goals vs P0 Features

Do exclusions conflict with must-have features?

- [ ] **4a. No P0 feature implicitly requires an OUT-scope item**
  - How: For each P0 feature, trace its dependencies. Verify none depend on OUT-scope items.
  - Pass: "User login" (P0) does not require "SSO integration" (OUT).
  - Fail: "Payment processing" (P0) requires "Refund management" which is OUT -- but refunds are part of payment flow.

- [ ] **4b. No P0 feature is partially specified because related features are OUT**
  - How: Check if any P0 feature has gaps because its natural completion crosses into OUT territory.
  - Pass: P0 features are self-contained within IN scope.
  - Fail: "User profile" (P0) lacks "profile image upload" because "media management" is OUT -- but profiles without images may not satisfy the JTBD.

- [ ] **4c. LATER items do not block P0 features**
  - How: Verify LATER features are additive, not prerequisites for P0 features.
  - Pass: LATER features build on top of P0 features without blocking them.
  - Fail: "API versioning" is LATER but P0 features assume versioned endpoints exist.

---

## 5. PoC Targets Riskiest Assumption

Does the proof of concept address the actual top risk?

- [ ] **5a. PoC assumption is the one that would invalidate the most architectural decisions if wrong**
  - How: List all assumptions from Phase 2 decisions. Rank by impact if wrong. PoC should target #1.
  - Pass: PoC tests the assumption that, if false, would require the most rework.
  - Fail: PoC tests an easily-verified assumption while a harder assumption goes untested.

- [ ] **5b. PoC success criteria are truly binary**
  - How: Read PoC success criteria. Verify no wiggle room -- either it passes or fails.
  - Pass: "API returns 200 with expected schema when called with test credentials."
  - Fail: "API seems to work for our use case" or "performance is acceptable."

- [ ] **5c. PoC pivot plan is actionable**
  - How: Read pivot plan. Verify it describes a concrete alternative, not just "try something else."
  - Pass: "If Convex does not support full-text search, switch to Supabase with pg_trgm extension."
  - Fail: "Find another database" or "reconsider the approach."

---

## 6. Internal Logic Checks

- [ ] **6a. State machine transitions are complete**
  - How: For each entity with states, verify every state has at least one outgoing transition (except terminal states) and at least one incoming transition (except initial state).
  - Pass: No orphan states, no dead-end non-terminal states.
  - Fail: Entity has "PENDING" state with no transitions leading to it.

- [ ] **6b. Access control is consistent with flows**
  - How: Verify that every flow step operates on entities the executing persona has permission to access.
  - Pass: "Admin creates user" flow and User entity has "Create: admin" in access control.
  - Fail: Flow says "user deletes own account" but entity access says "Delete: admin only."

- [ ] **6c. Error paths lead to recoverable states**
  - How: Trace each error path to its resolution. Verify the user or system can recover.
  - Pass: Every error path ends in a state where the user can retry, get help, or continue elsewhere.
  - Fail: Error path leaves the system in an undefined state with no recovery mechanism.

---

## Resolution Protocol

When an incoherence is found:

1. **Identify the root cause.** Which phase produced the conflicting element?
2. **Determine the "true" answer.** Usually this requires going back to user-validated decisions.
3. **Update the source file.** If PRD needs to change, add to Decision Log and increment version.
4. **Propagate the change.** Update all downstream files (test specs, tasks, CLAUDE.md).
5. **Re-audit the affected section.**

---

**Coherence Score: [ ] / 19 items**

---

*Generated by PRD Creator v2.0*
*Checklist version: 1.0.0*
