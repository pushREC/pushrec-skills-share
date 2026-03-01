# Anti-Hallucination Verification Checklist

The most dangerous PRD failure mode is confident fiction. This checklist catches fabricated API endpoints, invented library features, fictional service capabilities, and vague language that masks uncertainty.

Run this as the final quality gate. If any item fails, the PRD contains unverified claims that will break implementation.

---

## 1. External API Verification

Every API endpoint referenced in the PRD must be traced to a verified source.

- [ ] **1a. Every API endpoint exists in ~/api-docs/ or official documentation**
  - How: Extract all API endpoints from PRD Sections 8 and 9, specs/api-dependencies.md. For each, verify:
    - File exists at `~/api-docs/{service-name}/` with matching endpoint, OR
    - Official documentation URL is provided and accessible
  - Pass: Endpoint documented with HTTP method, request/response shape, auth requirements.
  - Fail: Endpoint appears in PRD but has no backing documentation. Mark with `UNVERIFIED -- source needed`.

- [ ] **1b. API response shapes match documented schemas**
  - How: Compare I/O examples in PRD Section 8 against actual API documentation.
  - Pass: Field names, types, and nesting match official docs exactly.
  - Fail: PRD says API returns `{ user: { name: "..." } }` but actual API returns `{ data: { attributes: { name: "..." } } }`.

- [ ] **1c. Rate limits are documented from official sources**
  - How: Verify rate limit claims in PRD Section 9 against API documentation.
  - Pass: Rate limits cited with source (e.g., "100 req/min per Cal.com API docs v2").
  - Fail: Rate limits are estimated or assumed without citation.

- [ ] **1d. Auth requirements match official documentation**
  - How: Verify auth type (API key, OAuth, Bearer token) and flow against official docs.
  - Pass: Auth type and required scopes documented from official source.
  - Fail: PRD says "API key auth" but service actually requires OAuth 2.0 with refresh tokens.

---

## 2. Library and Framework Verification

Every library, framework, or package must be a real, published package at the specified version.

- [ ] **2a. Every library exists in its package registry**
  - How: For each library in PRD Section 6, verify it exists on npm, PyPI, crates.io, or relevant registry.
  - Pass: Package exists, version specified is published.
  - Fail: Package name does not exist in registry, or specified version is not published.

- [ ] **2b. Library features used are available in the specified version**
  - How: For each library feature referenced in PRD, verify it exists in the pinned version's API.
  - Pass: Feature/method/hook exists in the documented version.
  - Fail: PRD references `useOptimistic()` from React but version is 18.x (feature is 19+).

- [ ] **2c. Library compatibility verified**
  - How: Check for known incompatibilities between libraries in the stack.
  - Pass: All libraries are compatible at their specified versions.
  - Fail: Library A requires Peer Dependency B v2 but stack specifies B v3.

---

## 3. Service Capability Verification

Claims about what external services can do must be verified, not assumed.

- [ ] **3a. Service capabilities match official feature lists**
  - How: For each external service (auth, payments, email, CDN), verify claimed capabilities.
  - Pass: "Clerk supports email + password + social login" -- verified against Clerk docs.
  - Fail: "Service X supports webhook retries" claimed but not documented by service.

- [ ] **3b. Service pricing/limits match current plans**
  - How: Verify pricing claims and free tier limits against current pricing pages.
  - Pass: "Convex free tier: 1M function calls/month" -- verified on pricing page.
  - Fail: Free tier limits are outdated or fabricated.

- [ ] **3c. Service availability in required regions**
  - How: If regulatory constraints require specific regions, verify services operate there.
  - Pass: All services available in required regions.
  - Fail: Service claims EU hosting but only offers US regions.

---

## 4. Assumption Audit

Every assumption must be explicitly marked and acknowledged.

- [ ] **4a. All assumptions are labeled, not hidden**
  - How: Search PRD for implicit assumptions. Every "should," "likely," "expected to" must be converted to an explicit `ASSUMPTION: [statement]` or verified.
  - Pass: Zero hidden assumptions. All are labeled or converted to verified facts.
  - Fail: PRD says "the API will return results in under 100ms" without verification or assumption label.

- [ ] **4b. Critical assumptions have validation plans**
  - How: For each labeled assumption, verify there is a plan to validate it (PoC, spike, or manual test).
  - Pass: Every critical assumption has a validation step in PoC or early phases.
  - Fail: Assumption exists but no plan to verify it before full implementation begins.

- [ ] **4c. CONTEXT REQUIRED items are visually distinct**
  - How: Every unresolved item must use the `CONTEXT REQUIRED` marker with explanation of what is needed.
  - Pass: Unresolved items are immediately visible and describe what input is needed to resolve them.
  - Fail: Gaps are hidden in normal prose, or CONTEXT REQUIRED is used without explanation.

---

## 5. Vague Language Elimination

The PRD must contain zero vague qualifiers. Every statement must be verifiable.

- [ ] **5a. Zero instances of banned vague terms**
  - Banned terms (search for ALL of these):
    - "probably"
    - "should work"
    - "typically"
    - "usually"
    - "standard"
    - "appropriate"
    - "intuitive"
    - "user-friendly"
    - "fast"
    - "secure"
    - "scalable"
    - "robust"
    - "seamless"
    - "elegant"
    - "clean"
    - "simple" (when used as a specification, not a design goal)
    - "best practice"
    - "industry standard"
    - "as needed"
    - "if applicable"
    - "etc."
  - How: Search every generated file for each banned term.
  - Pass: Zero instances found.
  - Fail: Any banned term found. Replace with concrete specification.

- [ ] **5b. Every performance claim has a number**
  - How: Search for performance-related language. Verify each has a measurable target.
  - Pass: "Response time <200ms at p95 with 100 concurrent users."
  - Fail: "The system should be responsive." or "Fast loading times."

- [ ] **5c. Every security claim has a verification method**
  - How: Search for security-related language. Verify each has a concrete test or audit method.
  - Pass: "All inputs sanitized using [library]. Verified by injection test suite in unit tests."
  - Fail: "The application is secure." or "Proper authentication."

---

## 6. Binary Certainty Check

Every claim in the PRD must be in one of two states: VERIFIED or CONTEXT REQUIRED. No middle ground.

- [ ] **6a. No hedging language in specification sections**
  - How: Search for "may," "might," "could," "possibly," "perhaps" in Sections 5-10.
  - Pass: Zero hedging terms in specification sections. Decision sections (Section 5) may use "if wrong" language.
  - Fail: "The API might return paginated results" -- either it does or it does not.

- [ ] **6b. Every "or" in specifications is an explicit branch, not ambiguity**
  - How: Search for "or" in acceptance criteria and specifications. Each must describe a known conditional branch, not an unresolved choice.
  - Pass: "Returns 200 (success) or 404 (not found)" -- known branches.
  - Fail: "Uses REST or GraphQL" -- unresolved design decision masquerading as specification.

---

## Severity Levels

| Severity | Meaning | Action |
|----------|---------|--------|
| CRITICAL | Fabricated API endpoint or invented library feature | PRD cannot ship. Fix immediately. |
| HIGH | Unverified assumption treated as fact | Mark as CONTEXT REQUIRED. Resolve before implementation. |
| MEDIUM | Vague language in specification | Replace with concrete specification. |
| LOW | Hedging in non-critical section | Resolve or mark as known uncertainty. |

---

## Resolution Protocol

For each failure:

1. **Classify severity** using the table above.
2. **CRITICAL/HIGH:** Stop. Verify the claim or mark CONTEXT REQUIRED. Do not proceed with unverified claims.
3. **MEDIUM:** Replace vague language with concrete specification. If the concrete value is unknown, mark CONTEXT REQUIRED.
4. **LOW:** Resolve if possible, document if not.
5. **Re-audit** after all fixes.

---

**Anti-Hallucination Score: [ ] / 18 items**

**CRITICAL failures: [ ] (must be 0 to pass)**
**HIGH failures: [ ] (must be 0 or resolved to pass)**

---

*Generated by PRD Creator v2.0*
*Checklist version: 1.0.0*
