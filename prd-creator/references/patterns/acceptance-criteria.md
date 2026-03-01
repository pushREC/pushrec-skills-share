# Acceptance Criteria — Declarative Predicate Patterns

Used in Phase 6. Guide for writing machine-parsable acceptance criteria that agents can verify.

---

## Format

```yaml
- feature: "[Feature Name]"
  criteria:
    - predicate: "[boolean expression that must be true]"
      when: "[condition/scenario under which this must hold]"
      test_level: unit | integration | e2e
```

**Rules:**
- Predicates must be evaluatable as true/false — no subjective language
- Each predicate maps to exactly one test
- `when` describes the precondition, not the test itself
- `test_level` determines where the test lives in CI

---

## Examples by Project Type

### WEB — User Authentication

```yaml
- feature: "User login"
  criteria:
    - predicate: "response.status == 200 AND response.body.token != null"
      when: "valid email and password provided"
      test_level: integration
    - predicate: "response.status == 401 AND response.body.error == 'invalid_credentials'"
      when: "wrong password provided"
      test_level: integration
    - predicate: "localStorage.getItem('auth_token') != null"
      when: "user completes login flow in browser"
      test_level: e2e
    - predicate: "redirect.url == '/dashboard'"
      when: "login succeeds"
      test_level: e2e
    - predicate: "loginButton.disabled == true AND spinner.visible == true"
      when: "form submitted and awaiting response"
      test_level: e2e
```

### API — Paginated List Endpoint

```yaml
- feature: "List items with pagination"
  criteria:
    - predicate: "response.body.items.length <= pageSize"
      when: "pageSize parameter provided"
      test_level: integration
    - predicate: "response.body.nextCursor != null"
      when: "more results exist beyond current page"
      test_level: integration
    - predicate: "response.body.items.length == 0 AND response.body.nextCursor == null"
      when: "no matching items exist"
      test_level: integration
    - predicate: "response.status == 400"
      when: "pageSize < 1 or pageSize > 100"
      test_level: unit
```

### CLI — File Conversion

```yaml
- feature: "Convert markdown to PDF"
  criteria:
    - predicate: "exitCode == 0 AND outputFile.exists() AND outputFile.size > 0"
      when: "valid markdown file provided as input"
      test_level: e2e
    - predicate: "exitCode == 1 AND stderr.includes('File not found')"
      when: "input file path does not exist"
      test_level: e2e
    - predicate: "exitCode == 0 AND stdout == ''"
      when: "valid input with --quiet flag"
      test_level: e2e
    - predicate: "outputFile.name == inputFile.stem + '.pdf'"
      when: "no --output flag provided"
      test_level: unit
```

### SKILL — Phase Transition

```yaml
- feature: "Phase completion validation"
  criteria:
    - predicate: "allExitCriteria.every(c => c.checked == true)"
      when: "skill attempts to move to next phase"
      test_level: integration
    - predicate: "userConfirmation.received == true"
      when: "all exit criteria met and phase transition proposed"
      test_level: integration
    - predicate: "phaseOutput.containsAllRequiredSections == true"
      when: "phase generates output document"
      test_level: unit
```

### AUTO — Webhook Processing

```yaml
- feature: "Process incoming webhook"
  criteria:
    - predicate: "event.status == 'processed' AND event.retryCount == 0"
      when: "valid webhook payload received with correct signature"
      test_level: integration
    - predicate: "event.status == 'rejected' AND response.status == 401"
      when: "webhook signature validation fails"
      test_level: integration
    - predicate: "deadLetterQueue.contains(event) AND event.retryCount == 3"
      when: "processing fails after max retries"
      test_level: integration
```

### DATA — Pipeline Execution

```yaml
- feature: "Daily ETL pipeline"
  criteria:
    - predicate: "sink.rowCount == source.rowCount - invalidRecords.count"
      when: "pipeline completes successfully"
      test_level: e2e
    - predicate: "sink.rowCount == previousRun.rowCount"
      when: "pipeline runs twice with same source data (idempotency)"
      test_level: integration
    - predicate: "checkpoint.saved == true AND checkpoint.offset == lastProcessedRecord"
      when: "pipeline interrupted mid-execution"
      test_level: integration
```

---

## Anti-Patterns

| Bad Criteria | Problem | Better Version |
|-------------|---------|---------------|
| "The feature works correctly" | Not testable — what does "correctly" mean? | `response.status == 200 AND body.id != null` |
| "Users can easily log in" | "Easily" is subjective | `login completes in < 3 steps AND < 10 seconds` |
| "The system handles errors gracefully" | "Gracefully" is undefined | `error response includes errorCode AND userMessage` |
| "Performance is acceptable" | No threshold | `p95 response time < 200ms` |
| "The UI is responsive" | No breakpoints | `layout adapts at 768px AND 1024px breakpoints` |
| "Data is secure" | No specifics | `passwords hashed with bcrypt(12) AND tokens expire in 3600s` |
| "Search returns relevant results" | "Relevant" is subjective | `search("john") returns all users where name.includes("john")` |

---

## Conversion Guide: User Story to Predicate

| User Story | Extracted Predicate |
|-----------|-------------------|
| "As a user, I want to log in" | `response.status == 200 AND token != null` when valid credentials |
| "The search should be fast" | `response.time < 200ms` when query has < 1000 results |
| "Errors should show helpful messages" | `error.message.length > 10 AND error.message.includes(fieldName)` |
| "Users should see their dashboard after login" | `currentRoute == '/dashboard'` when login succeeds |
| "The form should validate email" | `error.shown == true AND error.field == 'email'` when invalid email entered |
| "Data should sync across devices" | `device2.data == device1.data` when both online after device1 update |

**Process:**
1. Identify the ACTION in the story ("log in", "search", "validate")
2. Identify the EXPECTED OUTCOME ("token", "results", "error message")
3. Convert to boolean: `outcome == expected_value`
4. Add the `when` condition (what triggers this)
5. Assign test level based on scope (single function = unit, flow = integration, full journey = e2e)
