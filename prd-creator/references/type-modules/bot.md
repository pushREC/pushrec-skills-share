# BOT Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `BOT`. Load alongside the universal protocol in `references/guide.md`.

Covers: Discord bots, Slack apps, Telegram bots, multi-platform chat bots. Applies to both slash-command-driven bots and natural language conversational bots operating within messaging platforms.

---

## Phase 2: Architecture Questions (Type-Specific)

In addition to the universal architecture questions (build vs buy, simplest approach, riskiest assumption), ask:

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | **What platform(s)?** (Discord, Slack, Telegram, multi-platform) | Each platform has different APIs, event models, rate limits, and UI primitives (embeds, blocks, inline keyboards). Multi-platform requires an abstraction layer. |
| 2 | **Slash commands vs natural language vs both?** | Slash commands are structured and predictable. Natural language requires NLU/LLM integration and intent classification. Both requires routing between structured and unstructured input. |
| 3 | **What permission model?** (role-based, channel-based, user-based, open) | Determines who can use which commands, where. Admin commands need protection. Some bots restrict by guild role, channel, or individual user allowlist. |
| 4 | **Stateful conversations or stateless commands?** | Stateless: each command is independent. Stateful: bot remembers context across messages (multi-step forms, wizards, ongoing sessions). Stateful requires session storage and timeout handling. |
| 5 | **Hosting model?** (always-on server, serverless, edge workers) | Discord bots need persistent WebSocket connections (always-on). Slack apps can use HTTP endpoints (serverless-friendly). Telegram supports both webhook and polling modes. |

---

## Phase 4: Flow Mapping (Type-Specific)

Bot flows follow the **event/command-handler-response** pattern. Map every interaction path including platform-specific UI components.

### Flow Representation

```
[User action] → [Event received] → [Permission check] → [Rate limit check] → [Handler] → [Response]
                                        │                      │                   │
                                        ├── Denied → error msg ├── Limited → wait  ├── Success → formatted response
                                        └── Missing role → tip └── Cooldown → msg  └── Error → error response
```

### Required Flow Types

1. **Command Flows**
   - User invokes command → validate arguments → check permissions → execute handler → format response → send
   - Include argument validation errors with helpful usage hints
   - Map subcommand trees (e.g., `/config set`, `/config get`, `/config reset`)

2. **Event Handler Flows**
   - Event fires (message, reaction, member join, channel update) → filter → process → respond/log
   - Document which events the bot listens to and what triggers processing vs ignoring
   - Map event chains (e.g., reaction added → check if it is a poll → tally votes → update embed)

3. **Permission Check Flows**
   ```
   Command received → Check bot permissions in channel → Check user role/permissions
   ├── Bot missing permissions → "I need [permission] to do that. Ask a server admin to update my role."
   ├── User lacks role → "This command requires the [role] role."
   └── All checks pass → proceed to handler
   ```

4. **Rate Limiting Flows**
   ```
   Command received → Check rate limit bucket
   ├── Under limit → process command, increment counter
   ├── At limit → "You're using this command too quickly. Try again in [X] seconds."
   └── Global limit → queue or defer processing
   ```

5. **Multi-Step Interaction Flows**
   - Button click → update message → await next action → timeout after N seconds
   - Modal submit → validate input → process → confirm
   - Select menu change → filter results → update display
   - Reaction-based flows → add/remove reaction → update state

### Non-Technical Guidance

"Think about every way someone interacts with your bot. What commands do they type? What buttons do they click? What happens when they do something they're not allowed to? What happens when too many people use it at once?"

---

## Phase 7: Detail Enrichment (Type-Specific)

This phase eliminates all ambiguity in bot behavior. Every command, every event, every response format must be fully specified.

### 7.1 Command Specifications

For each command the bot supports:

```yaml
commands:
  - name: /remind
    description: "Set a reminder for yourself or a channel"
    arguments:
      - name: time
        type: string
        required: true
        description: "When to remind (e.g., '30m', '2h', 'tomorrow 9am')"
        validation: "Must be a parseable time expression, minimum 1 minute, maximum 30 days"
      - name: message
        type: string
        required: true
        description: "The reminder message"
        max_length: 500
      - name: channel
        type: channel
        required: false
        description: "Channel to post reminder in (defaults to current)"
    permissions:
      required_roles: []           # anyone can use
      required_bot_permissions: [SEND_MESSAGES]
      channel_restrictions: []     # works in any channel
    response:
      format: ephemeral_embed      # ephemeral | public | embed | ephemeral_embed
      success: |
        **Reminder Set**
        I'll remind you in {time}: "{message}"
      error_invalid_time: "I couldn't understand that time. Try formats like '30m', '2h', or 'tomorrow 9am'."
      error_too_long: "Reminder messages must be under 500 characters."
    cooldown:
      per_user: 5_seconds
      per_channel: null
      per_guild: null
```

### 7.2 Event Handlers

For each event the bot processes:

```yaml
event_handlers:
  - event: message_create
    filter:
      - "message is NOT from a bot"
      - "message is in a monitored channel"
      - "message matches keyword pattern OR mentions bot"
    behavior: |
      1. Check if message matches any auto-response trigger
      2. If match: generate response using configured template
      3. If mention without command: respond with help prompt
      4. Log message metadata for analytics (never log content in non-monitored channels)
    rate_limit: 1 response per user per 10 seconds in same channel

  - event: member_join
    filter:
      - "guild has welcome message enabled"
    behavior: |
      1. Send welcome embed to configured welcome channel
      2. Assign auto-role if configured
      3. Send DM welcome message if DM welcome enabled
      4. Log join event
    error_handling:
      dm_blocked: "Skip DM silently, still post to welcome channel"
      missing_permissions: "Log warning, skip auto-role assignment"

  - event: reaction_add
    filter:
      - "reaction is on a tracked message (poll, role-select, starboard)"
    behavior: |
      1. Identify message type (poll, role-select, starboard)
      2. Execute type-specific handler
      3. Update message embed if needed
```

### 7.3 Permission Model

```yaml
permissions:
  tiers:
    - name: everyone
      description: "All server members"
      commands: [/help, /ping, /remind, /info]

    - name: moderator
      description: "Members with Manage Messages permission or Moderator role"
      commands: [/warn, /mute, /purge, /slowmode]
      check: "user.hasPermission('MANAGE_MESSAGES') OR user.roles.includes('Moderator')"

    - name: admin
      description: "Members with Administrator permission or Admin role"
      commands: [/config, /setup, /toggle, /export]
      check: "user.hasPermission('ADMINISTRATOR') OR user.roles.includes('Admin')"

    - name: owner
      description: "Server owner or bot developer"
      commands: [/eval, /shutdown, /debug]
      check: "guild.ownerId === user.id OR config.developerIds.includes(user.id)"

  bot_permissions_required:
    minimum: [SEND_MESSAGES, EMBED_LINKS, READ_MESSAGE_HISTORY]
    for_moderation: [MANAGE_MESSAGES, KICK_MEMBERS, BAN_MEMBERS, MANAGE_ROLES]
    for_voice: [CONNECT, SPEAK]
    missing_permission_response: "I'm missing the **{permission}** permission. Please ask a server admin to update my role."
```

### 7.4 Rate Limiting

```yaml
rate_limits:
  per_user:
    commands: 5 per 10 seconds
    message_response: "Slow down! You can use commands again in {remaining} seconds."
    behavior: reject_with_message

  per_channel:
    bot_messages: 10 per 30 seconds
    behavior: queue_and_batch    # batch multiple responses into one message

  per_guild:
    api_calls: 50 per minute     # platform API rate limit budget
    behavior: queue_with_priority

  global:
    concurrent_requests: 100
    behavior: shed_load           # drop lowest-priority requests

  cooldowns:
    display_format: "This command is on cooldown. Try again <t:{timestamp}:R>."
    bypass_roles: [admin, owner]
```

### 7.5 Message Formatting

Platform-specific formatting for rich responses:

**Discord Embeds:**
```yaml
embed_templates:
  success:
    color: 0x57F287              # green
    title: "{action} Complete"
    description: "{details}"
    footer: "Requested by {user}"
    timestamp: true

  error:
    color: 0xED4245              # red
    title: "Error"
    description: "{error_message}"
    footer: "Use /help for command usage"

  info:
    color: 0x5865F2              # blurple
    fields:
      - name: "{field_name}"
        value: "{field_value}"
        inline: true
```

**Interactive Components:**
```yaml
components:
  buttons:
    - style: primary             # primary | secondary | success | danger | link
      label: "Confirm"
      custom_id: "confirm_{action_id}"
      timeout_seconds: 60
      on_timeout: "disable all buttons, update embed with 'Timed out'"

  select_menus:
    - placeholder: "Select an option..."
      min_values: 1
      max_values: 1
      options:
        - label: "{option}"
          value: "{value}"
          description: "{description}"
          emoji: "{emoji}"

  modals:
    - title: "Create Reminder"
      fields:
        - label: "Message"
          style: paragraph
          required: true
          max_length: 500
          placeholder: "What should I remind you about?"
```

### 7.6 Error Responses

```yaml
error_responses:
  user_facing:
    unknown_command: "I don't recognize that command. Use `/help` to see available commands."
    invalid_arguments: "Invalid usage. Expected: `{usage_string}`\nExample: `{example}`"
    permission_denied: "You don't have permission to use this command. Required: **{required_role}**"
    bot_error: "Something went wrong on my end. The error has been logged. Please try again in a moment."
    maintenance: "I'm currently undergoing maintenance. I'll be back shortly!"

  logging:
    log_channel: configured per guild
    log_format: "[{timestamp}] [{severity}] {guild}#{channel} @{user}: {error_type} — {details}"
    alert_threshold: 10 errors per minute triggers notification to bot developer
    alert_method: DM to developer + webhook to monitoring channel
```

### 7.7 Multi-Step Interactions

```yaml
multi_step:
  setup_wizard:
    steps:
      - prompt: "What channel should I use for welcome messages?"
        input_type: channel_select
        timeout: 120_seconds
      - prompt: "What role should new members receive?"
        input_type: role_select
        timeout: 120_seconds
      - prompt: "Here's your configuration. Does this look right?"
        input_type: confirm_buttons
        timeout: 60_seconds
    on_timeout: "Setup timed out. Run `/setup` again to restart."
    on_cancel: "Setup cancelled. No changes were made."
    state_storage: in_memory_with_guild_id_key
    concurrent_sessions: 1 per guild (new setup cancels previous)

  conversation_flow:
    max_turns: 10
    idle_timeout: 300_seconds
    cancel_keywords: ["cancel", "stop", "quit", "nevermind"]
    cancel_response: "Cancelled. No changes were made."
```

### 7.8 Rich Media

```yaml
rich_media:
  image_attachments:
    max_size_mb: 8
    supported_formats: [png, jpg, gif, webp]
    auto_embed: true

  file_attachments:
    max_size_mb: 25              # platform limit
    supported_types: [csv, json, txt, log]
    preview: first_10_lines

  embed_layouts:
    list_view:
      max_items: 25              # Discord embed field limit
      pagination: button_based
      page_indicator: "Page {current}/{total}"
    detail_view:
      thumbnail: true
      fields_inline: true
      max_fields: 25
```

---

## Phase 8: Data Architecture (Type-Specific)

### Command Registry Schema

```typescript
interface CommandDefinition {
  name: string;
  description: string;
  arguments: ArgumentDefinition[];
  permissions: {
    requiredRoles: string[];
    requiredBotPermissions: string[];
    channelRestrictions: string[];
  };
  cooldown: {
    perUser: number;        // seconds
    perChannel?: number;
    perGuild?: number;
  };
  enabled: boolean;
  guildOverrides: Record<string, Partial<CommandDefinition>>;
}

interface ArgumentDefinition {
  name: string;
  type: "string" | "integer" | "boolean" | "user" | "channel" | "role" | "attachment";
  required: boolean;
  description: string;
  choices?: Array<{ name: string; value: string }>;
  minValue?: number;
  maxValue?: number;
  minLength?: number;
  maxLength?: number;
}
```

### User/Guild Settings Storage

```typescript
interface GuildSettings {
  guildId: string;
  prefix?: string;              // for legacy message-based commands
  welcomeChannel?: string;
  logChannel?: string;
  autoRole?: string;
  enabledModules: string[];
  disabledCommands: string[];
  customResponses: Record<string, string>;
  locale: string;
  timezone: string;
  updatedAt: number;
}

interface UserSettings {
  userId: string;
  reminders: Array<{
    id: string;
    message: string;
    triggerAt: number;
    channelId: string;
    guildId: string;
    recurring?: { interval: string; until?: number };
  }>;
  preferences: {
    dmNotifications: boolean;
    ephemeralResponses: boolean;
    locale?: string;
  };
}
```

### Conversation State

```typescript
interface ConversationState {
  userId: string;
  guildId: string;
  channelId: string;
  flowName: string;
  currentStep: number;
  collectedData: Record<string, unknown>;
  startedAt: number;
  expiresAt: number;
  messageIds: string[];          // messages to clean up on completion/timeout
}
```

### Analytics/Logging Schema

```typescript
interface CommandLog {
  id: string;
  timestamp: number;
  guildId: string;
  channelId: string;
  userId: string;
  command: string;
  arguments: Record<string, unknown>;
  executionTimeMs: number;
  success: boolean;
  errorType?: string;
  responseType: "ephemeral" | "public" | "embed" | "dm";
}

interface BotAnalytics {
  guildId: string;
  period: string;               // "2026-03-01" daily, "2026-W09" weekly
  commandCounts: Record<string, number>;
  uniqueUsers: number;
  errorCount: number;
  avgResponseTimeMs: number;
  topCommands: Array<{ command: string; count: number }>;
}
```

---

## Phase 9: Test Specification (Type-Specific)

### Command Simulation Tests

```yaml
- test: "/remind sets a reminder and fires at the correct time"
  type: e2e
  setup:
    guild: test_guild
    channel: test_channel
    user: { id: "user1", roles: ["member"] }
  steps:
    - action: invoke /remind time:"30m" message:"Check email"
      expected:
        response_type: ephemeral_embed
        embed_contains: "I'll remind you in 30 minutes"
    - action: advance_time 30 minutes
      expected:
        message_sent_to: test_channel
        message_contains: "@user1 Reminder: Check email"
  cleanup: delete_test_reminder
```

### Permission Check Tests

```yaml
- test: "Non-admin cannot use /config command"
  type: unit
  given: { user_roles: ["member"], command: "/config" }
  when: user invokes /config set welcome_channel:#general
  then:
    response_type: ephemeral
    response_contains: "You don't have permission"
    config_unchanged: true

- test: "Admin can use /config command"
  type: unit
  given: { user_roles: ["admin"], command: "/config" }
  when: user invokes /config set welcome_channel:#general
  then:
    response_type: ephemeral_embed
    response_contains: "Welcome channel updated"
    guild_settings.welcomeChannel: "#general"

- test: "Bot responds with missing permission message when lacking MANAGE_MESSAGES"
  type: unit
  given: { bot_permissions: [SEND_MESSAGES], command: "/purge" }
  when: admin invokes /purge count:10
  then:
    response_contains: "I'm missing the **Manage Messages** permission"
```

### Rate Limit Behavior Tests

```yaml
- test: "User rate limited after 5 commands in 10 seconds"
  type: integration
  steps:
    - action: invoke /ping 5 times in rapid succession
      expected: all 5 succeed
    - action: invoke /ping a 6th time within 10 seconds
      expected:
        response_type: ephemeral
        response_contains: "Slow down"
        response_contains: cooldown_timestamp
    - action: wait 10 seconds, invoke /ping again
      expected: succeeds normally

- test: "Admin bypasses cooldown"
  type: unit
  given: { user_roles: ["admin"] }
  when: user exceeds rate limit
  then: command executes normally (no cooldown applied)
```

### Multi-Step Interaction Tests

```yaml
- test: "Setup wizard completes all steps and saves configuration"
  type: integration
  steps:
    - action: invoke /setup
      expected: prompt for welcome channel with channel select menu
    - action: select #welcome channel
      expected: prompt for auto-role with role select menu
    - action: select @Member role
      expected: confirmation embed with summary and confirm/cancel buttons
    - action: click Confirm button
      expected:
        response: "Setup complete!"
        guild_settings:
          welcomeChannel: "#welcome"
          autoRole: "@Member"

- test: "Setup wizard handles timeout"
  type: integration
  steps:
    - action: invoke /setup
      expected: prompt for welcome channel
    - action: wait 120 seconds without responding
      expected:
        message_updated: "Setup timed out. Run /setup again to restart."
        buttons_disabled: true
        no_settings_changed: true
```

### Cross-Platform Tests (if multi-platform)

```yaml
- test: "Same command produces platform-appropriate response"
  type: integration
  platforms: [discord, slack, telegram]
  command: /help
  expected:
    discord: embed with fields and buttons
    slack: blocks with sections and button actions
    telegram: inline keyboard with callback buttons
  verify: all contain same information, different formatting
```

---

## Phase 10: Sprint Planning (Type-Specific)

Bot builds follow this phase ordering:

```yaml
phases:
  - phase: "Phase 1: Bot Scaffold + Platform Connection"
    goal: "Bot connects to platform, responds to /ping"
    deliverable: "Bot online, responds to a test command"
    estimated_agent_time: "10 min"

  - phase: "Phase 2: Command Framework"
    goal: "Command registration, argument parsing, permission middleware, error handling"
    deliverable: "Framework processes commands with validation and permissions"
    depends_on: [Phase 1]
    estimated_agent_time: "15 min"

  - phase: "Phase 3: Core Commands"
    goal: "Implement all P0 commands with full argument handling and responses"
    deliverable: "All primary commands work end-to-end"
    depends_on: [Phase 2]
    estimated_agent_time: "15 min"

  - phase: "Phase 4: Event Handlers"
    goal: "Implement all event listeners (message, reaction, member events)"
    deliverable: "Bot responds to configured events correctly"
    depends_on: [Phase 2]
    estimated_agent_time: "10 min"

  - phase: "Phase 5: Permissions + Rate Limiting"
    goal: "Role-based access control, cooldowns, rate limit buckets"
    deliverable: "Unauthorized commands rejected, rate limits enforced"
    depends_on: [Phase 3, Phase 4]
    estimated_agent_time: "10 min"

  - phase: "Phase 6: Rich Interactions"
    goal: "Buttons, select menus, modals, multi-step wizards, embeds"
    deliverable: "Interactive components work with timeout and cancel handling"
    depends_on: [Phase 3]
    estimated_agent_time: "15 min"

  - phase: "Phase 7: Monitoring + Analytics"
    goal: "Command logging, error tracking, usage analytics, health checks"
    deliverable: "Log channel receives formatted events, analytics queryable"
    depends_on: [Phase 5, Phase 6]
    estimated_agent_time: "10 min"

  - phase: "Phase 8: End-to-End Testing"
    goal: "Full test suite: command simulation, permissions, rate limits, interactions"
    deliverable: "All test specs from Phase 9 passing"
    depends_on: [Phase 7]
    estimated_agent_time: "15 min"
```

---

## Phase 11: Project Scaffolding (Type-Specific)

In addition to the universal project structure, BOT projects generate:

```
specs/
├── command-reference.md       # Complete command documentation
│                               # - Command name, description, usage
│                               # - Arguments with types and validation
│                               # - Permission requirements
│                               # - Response format and examples
│                               # - Cooldown configuration
│                               # - Subcommand trees
│
└── event-handlers.md          # Event handler specifications
                                # - Event type and filter conditions
                                # - Processing behavior
                                # - Response patterns
                                # - Error handling per event
                                # - Rate limiting per event type
```

### command-reference.md Structure

```markdown
# Command Reference

## /command_name
- **Description:** [plain language]
- **Usage:** `/command_name <required_arg> [optional_arg]`
- **Arguments:**
  | Name | Type | Required | Description | Validation |
  |------|------|----------|-------------|------------|
  | arg1 | string | yes | ... | max 100 chars |
- **Permissions:** [required role or permission]
- **Cooldown:** [per-user, per-channel, per-guild]
- **Response Format:** [ephemeral/public/embed]
- **Example:**
  - Input: `/command_name arg1:"value"`
  - Response: [exact response text/embed]
- **Error Cases:**
  | Condition | Response |
  |-----------|----------|
  | Missing arg | "..." |
  | Invalid value | "..." |
```

### event-handlers.md Structure

```markdown
# Event Handlers

## Event: [event_type]
- **Filter:** [conditions that trigger processing]
- **Behavior:** [step-by-step processing logic]
- **Response:** [what the bot does — message, reaction, role change, log]
- **Rate Limit:** [per-user, per-channel throttling]
- **Error Handling:** [what happens when processing fails]
```
