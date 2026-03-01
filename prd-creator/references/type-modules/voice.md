# VOICE Type Module — PRD Creator v2.0

## When This Module Activates

Activated when Phase 1 classifies project as `VOICE`. Load alongside the universal protocol in `references/guide.md`.

Covers: AI voice agents, conversational IVR systems, telephone bots, voice-enabled assistants. Platforms include ElevenLabs, Retell AI, LiveKit, Twilio, Vonage, Amazon Connect, and custom STT/TTS pipelines.

---

## Phase 2: Architecture Questions (Type-Specific)

In addition to the universal architecture questions (build vs buy, simplest approach, riskiest assumption), ask:

| # | Question | Why It Matters |
|---|----------|---------------|
| 1 | **What voice platform?** (ElevenLabs, Retell AI, LiveKit, Twilio, custom) | Determines SDK, latency profile, cost model, and available voice library. Each platform has different conversation design primitives. |
| 2 | **What is the conversation design approach?** (scripted, semi-scripted, free-form LLM, hybrid) | Scripted agents use intent trees; LLM agents need guardrails and prompt engineering. Hybrid blends both. Architecture differs fundamentally. |
| 3 | **Does the agent need to hand off to a human?** (never, conditional, always-available) | Handoff requires transfer protocols, context passing, queue management, and CRM integration. Changes the entire fallback architecture. |
| 4 | **What languages and accents must be supported?** (single language, multilingual, accent variants) | Multi-language requires per-language intent models, TTS voices, and prompt variants. Accent support affects STT accuracy thresholds. |
| 5 | **What telephony integration is required?** (inbound, outbound, both, none — browser only) | Telephony adds SIP trunking, phone number provisioning, DTMF handling, call recording compliance, and transfer mechanics. Browser-only is simpler. |

---

## Phase 4: Flow Mapping (Type-Specific)

Voice flows follow the **utterance-intent-response** pattern. Map every conversation path as a tree with branches.

### Flow Representation

```
[Caller speaks] → [STT transcription] → [Intent recognition] → [Response generation] → [TTS playback] → [Next turn]
                                            │
                                            ├── High confidence → Execute intent handler
                                            ├── Medium confidence → Clarification prompt
                                            └── Low confidence → Fallback path
```

### Required Flow Types

1. **Conversation Trees with Branching**
   - Map each conversation as a directed graph from greeting to closing
   - Every node: agent utterance + expected user responses + transitions
   - Mark decision points: "If user says X → go to node Y"
   - Include loops (user asks to repeat, agent asks for clarification)

2. **Fallback/Escalation Paths**
   ```
   Low confidence → "I didn't catch that. Could you rephrase?" (attempt 1)
   Low confidence → "Let me make sure I understand. Did you mean...?" (attempt 2)
   Low confidence → "Let me connect you with someone who can help." (attempt 3 → human handoff)
   ```

3. **Session Management Flows**
   - Session start: greeting, caller identification, context loading
   - Session persistence: what state survives across turns
   - Session end: summary, confirmation, farewell
   - Session timeout: inactivity detection, "Are you still there?", graceful close

4. **Interruption Handling Flows**
   - Barge-in: caller speaks while agent is talking
   - Mid-sentence correction: "No wait, I meant..."
   - Topic switch: caller changes subject mid-flow

### Non-Technical Guidance

"Think of each conversation like a choose-your-own-adventure. What does the agent say first? What might the caller say back? For each response, what happens next? And what happens when the caller says something unexpected?"

---

## Phase 7: Detail Enrichment (Type-Specific)

This is the most critical phase for voice agents. Every ambiguity in conversation design becomes a failure in production.

### 7.1 Conversation Design

Define the complete conversation script for every flow:

**Greeting:**
```yaml
greeting:
  first_time: "Hi, this is [Agent Name] from [Company]. How can I help you today?"
  returning: "Welcome back, [Caller Name]. How can I help you today?"
  after_hours: "Thanks for calling [Company]. Our office is currently closed. I can still help with [available services] or schedule a callback."
```

**Main Flows:** For each conversation flow, define:
- Agent utterances (exact wording, including SSML markup)
- Expected caller responses (3-5 variations per intent)
- Transition logic (what triggers the next step)
- Confirmation patterns ("Just to confirm, you'd like to...")

**Closing:**
```yaml
closing:
  success: "Great, that's all taken care of. Is there anything else I can help with?"
  no_resolution: "I'm sorry I wasn't able to resolve that today. Let me transfer you to [department]."
  goodbye: "Thanks for calling [Company]. Have a great day!"
```

**Error Recovery:**
```yaml
error_recovery:
  no_speech_detected: "I didn't hear anything. Are you still there?"
  garbled_audio: "I'm having trouble hearing you. Could you speak a little louder or move to a quieter spot?"
  system_error: "I'm experiencing a technical issue. Let me transfer you to a team member who can help."
```

### 7.2 Intent Mapping

For each intent the agent must recognize:

```yaml
intents:
  - name: schedule_appointment
    description: "Caller wants to book, reschedule, or check an appointment"
    utterance_examples:
      - "I need to schedule an appointment"
      - "Can I book a time for next week?"
      - "I want to reschedule my visit"
      - "When is my next appointment?"
      - "Do you have anything available on Thursday?"
    confidence_threshold: 0.75
    disambiguation:
      - if_confused_with: check_status
        clarify: "Are you looking to schedule a new appointment, or check on an existing one?"
    required_entities:
      - name: date
        type: datetime
        prompt_if_missing: "What date works best for you?"
      - name: service_type
        type: enum[consultation, followup, emergency]
        prompt_if_missing: "What type of appointment do you need?"
```

### 7.3 Response Templates

Define response templates with SSML markup for natural speech:

```xml
<speak>
  <prosody rate="medium" pitch="medium">
    Great, I've scheduled your appointment for
    <say-as interpret-as="date" format="md">{{date}}</say-as>
    at <say-as interpret-as="time" format="hms12">{{time}}</say-as>.
  </prosody>
  <break time="500ms"/>
  <prosody rate="medium">
    You'll receive a confirmation text shortly.
  </prosody>
</speak>
```

Specify for each response:
- SSML markup (pauses, emphasis, speech rate adjustments)
- Dynamic variable insertion points
- Pronunciation overrides for domain-specific terms
- Emotional tone markers (empathetic, professional, urgent)

### 7.4 Fallback Paths

Define the complete fallback chain:

| Attempt | Trigger | Agent Response | Next Action |
|---------|---------|---------------|-------------|
| 1 | Low confidence (<0.5) | "I didn't quite catch that. Could you say that again?" | Re-listen |
| 2 | Low confidence again | "Let me make sure I understand. Are you asking about [best guess]?" | Confirm/deny |
| 3 | Still unclear | "I want to make sure you get the right help. Let me connect you with a team member." | Human handoff |
| N/A | Caller says "agent" or "representative" | "Of course, let me transfer you now." | Immediate handoff |
| N/A | Caller is frustrated (sentiment) | "I understand this is frustrating. Let me get you to someone who can help right away." | Priority handoff |

### 7.5 Handoff Protocols

```yaml
handoff:
  to_human:
    trigger: ["3 failed attempts", "caller requests", "frustration detected", "out-of-scope topic"]
    context_passed: [caller_name, call_duration, conversation_summary, intent_detected, entities_collected]
    transfer_method: warm_transfer  # warm_transfer | cold_transfer | callback_queue
    hold_message: "I'm transferring you now. A team member will be with you shortly."
    hold_music: true
    max_hold_time_seconds: 120
    fallback_if_no_agent: "All team members are currently busy. Can I schedule a callback?"
  to_different_agent:
    trigger: ["language mismatch", "department routing", "specialized topic"]
    context_passed: [full_conversation_transcript, detected_language, routing_reason]
  to_ivr_menu:
    trigger: ["caller requests menu", "multi-department routing needed"]
    return_context: true  # preserve conversation state if caller returns
```

### 7.6 Voice Characteristics

```yaml
voice:
  voice_id: "sarah_professional"  # platform-specific voice identifier
  speed: 1.0                      # 0.5 (slow) to 2.0 (fast), 1.0 = natural
  pitch: "medium"                 # low | medium | high
  language: "en-US"
  accent: "neutral_american"
  warmth: 0.7                     # 0.0 (robotic) to 1.0 (warm) — platform dependent
  stability: 0.8                  # voice consistency — platform dependent
  filler_words: false             # "um", "uh" — some platforms support for naturalness
```

### 7.7 Telephony

```yaml
telephony:
  direction: both                # inbound | outbound | both
  inbound:
    phone_numbers: ["+1-555-0100"]
    ring_timeout_seconds: 30
    voicemail_greeting: "..."
  outbound:
    caller_id: "+1-555-0100"
    max_attempts: 3
    retry_interval_hours: 24
    calling_hours: "09:00-17:00 EST"
  call_recording:
    enabled: true
    consent_prompt: "This call may be recorded for quality purposes."
    storage_duration_days: 90
  dtmf_handling:
    enabled: true
    menu_options:
      "1": route_to_sales
      "2": route_to_support
      "0": route_to_human
  call_transfer:
    method: sip_refer          # sip_refer | conference | redirect
    warm_transfer_timeout: 30
```

### 7.8 Latency Requirements

```yaml
latency:
  stt_latency_ms: 300          # speech-to-text processing target
  llm_response_ms: 500         # intent processing / LLM generation target
  tts_latency_ms: 200          # text-to-speech rendering target
  total_turn_time_ms: 1200     # max acceptable silence between caller finishing and agent starting
  first_byte_audio_ms: 800     # time to first audio byte after caller stops speaking
  streaming_tts: true          # stream audio as generated vs wait for full response
```

### 7.9 Interruption Handling

```yaml
interruption:
  barge_in:
    enabled: true
    sensitivity: medium          # low | medium | high — how easily caller interrupts agent
    behavior: stop_and_listen    # stop_and_listen | finish_sentence | ignore
  graceful_interruption:
    detect_phrases: ["wait", "hold on", "actually", "no no"]
    response: "Of course, go ahead."
  queue_management:
    if_interrupted_mid_action: queue_and_confirm  # queue_and_confirm | discard | ask_again
    confirmation: "Before that, let me confirm — should I still [pending action]?"
```

---

## Phase 8: Data Architecture (Type-Specific)

### Conversation State Schema

```typescript
interface ConversationState {
  sessionId: string;
  callerId: string;
  callerName?: string;
  currentNode: string;           // position in conversation tree
  collectedEntities: Record<string, unknown>;
  intentHistory: Array<{
    intent: string;
    confidence: number;
    timestamp: number;
  }>;
  turnCount: number;
  fallbackCount: number;
  sentiment: "positive" | "neutral" | "frustrated";
  language: string;
}
```

### Session Data Structure

```typescript
interface VoiceSession {
  id: string;
  startedAt: number;
  endedAt?: number;
  direction: "inbound" | "outbound";
  phoneNumber: string;
  duration_seconds: number;
  outcome: "resolved" | "transferred" | "voicemail" | "dropped" | "callback_scheduled";
  conversationState: ConversationState;
  recording_url?: string;
  transcript: Array<{ speaker: "agent" | "caller"; text: string; timestamp: number }>;
}
```

### Call Metadata Format

```typescript
interface CallMetadata {
  callSid: string;              // telephony provider call ID
  from: string;
  to: string;
  direction: "inbound" | "outbound";
  region: string;
  carrier?: string;
  callQuality: { mos: number; jitter_ms: number; packet_loss: number };
}
```

### Intent/Entity Definitions

```typescript
interface IntentDefinition {
  name: string;
  description: string;
  examples: string[];
  confidenceThreshold: number;
  requiredEntities: EntityDefinition[];
  optionalEntities: EntityDefinition[];
}

interface EntityDefinition {
  name: string;
  type: "string" | "number" | "datetime" | "enum" | "boolean";
  enumValues?: string[];
  promptIfMissing: string;
  validationRule?: string;
}
```

---

## Phase 9: Test Specification (Type-Specific)

### Conversation Simulation Tests

```yaml
- test: "Complete appointment scheduling happy path"
  type: e2e
  setup: { caller_number: "+1-555-0199", time: "business_hours" }
  steps:
    - caller_says: "I'd like to schedule an appointment"
      agent_should: recognize intent "schedule_appointment" with confidence > 0.75
    - agent_asks: date preference (entity prompt)
    - caller_says: "Next Tuesday at 2pm"
      agent_should: extract date entity and time entity
    - agent_confirms: appointment details
    - caller_says: "Yes, that's correct"
      agent_should: complete booking and provide confirmation
  expected_outcome: appointment_created
  max_turns: 8
```

### Intent Recognition Accuracy Tests

```yaml
- test: "Intent classification accuracy for schedule_appointment"
  type: unit
  test_utterances:
    - input: "Book me in for next week"
      expected_intent: schedule_appointment
      min_confidence: 0.75
    - input: "What's the weather like?"
      expected_intent: out_of_scope
    - input: "Cancel my booking"
      expected_intent: cancel_appointment  # NOT schedule_appointment
  accuracy_target: 0.90  # 90% of test utterances correctly classified
```

### Fallback Handling Tests

```yaml
- test: "Three consecutive low-confidence utterances trigger human handoff"
  type: integration
  steps:
    - caller_says: "[unintelligible]"
      agent_should: request clarification (attempt 1)
    - caller_says: "[unintelligible]"
      agent_should: offer best guess (attempt 2)
    - caller_says: "[unintelligible]"
      agent_should: initiate human handoff with conversation context
  verify: handoff_context includes [caller_id, turn_count, intent_history]
```

### Latency Benchmarks

```yaml
- test: "Turn-around time within latency budget"
  type: performance
  scenario: standard_greeting_response
  measurements:
    - metric: stt_latency
      target_ms: 300
      p95_max_ms: 500
    - metric: processing_latency
      target_ms: 500
      p95_max_ms: 800
    - metric: tts_first_byte
      target_ms: 200
      p95_max_ms: 400
    - metric: total_turn_time
      target_ms: 1200
      p95_max_ms: 1800
  load: 50_concurrent_calls
```

### Telephony Integration Tests

```yaml
- test: "Inbound call routing and session initialization"
  type: integration
  steps:
    - action: simulate inbound call to provisioned number
      verify: call answered within ring_timeout
    - action: play consent prompt if recording enabled
      verify: recording starts after consent
    - action: agent delivers greeting
      verify: greeting matches first_time template
    - action: simulate DTMF "1"
      verify: routes to sales flow

- test: "Warm transfer preserves context"
  type: integration
  steps:
    - action: build conversation with 3 collected entities
    - action: trigger human handoff
    - verify: receiving agent receives caller_name, conversation_summary, collected entities
    - verify: hold time < max_hold_time_seconds
```

---

## Phase 10: Sprint Planning (Type-Specific)

Voice agent builds follow this phase ordering:

```yaml
phases:
  - phase: "Phase 1: Voice Platform Configuration"
    goal: "SDK setup, voice selection, basic telephony config"
    deliverable: "Agent answers a call, plays greeting, hangs up"
    estimated_agent_time: "10 min"

  - phase: "Phase 2: Intent Mapping + Entity Extraction"
    goal: "All intents defined with utterance examples and entity schemas"
    deliverable: "Agent classifies test utterances with target accuracy"
    depends_on: [Phase 1]
    estimated_agent_time: "15 min"

  - phase: "Phase 3: Core Conversation Flows"
    goal: "Happy-path conversation trees for all primary use cases"
    deliverable: "Agent completes primary flow end-to-end in simulation"
    depends_on: [Phase 2]
    estimated_agent_time: "15 min"

  - phase: "Phase 4: Fallback + Error Handling"
    goal: "Fallback chain, disambiguation, error recovery phrases"
    deliverable: "Agent handles 3 consecutive low-confidence turns gracefully"
    depends_on: [Phase 3]
    estimated_agent_time: "10 min"

  - phase: "Phase 5: Telephony Integration"
    goal: "Inbound/outbound calling, DTMF, call recording, transfers"
    deliverable: "Agent handles real phone call with recording and transfer"
    depends_on: [Phase 3]
    estimated_agent_time: "15 min"

  - phase: "Phase 6: Monitoring + Analytics"
    goal: "Call logging, intent analytics, sentiment tracking, alerts"
    deliverable: "Dashboard shows call volume, resolution rate, avg handle time"
    depends_on: [Phase 4, Phase 5]
    estimated_agent_time: "10 min"

  - phase: "Phase 7: End-to-End Testing"
    goal: "Full test suite: conversation simulation, latency, telephony"
    deliverable: "All test specs from Phase 9 passing"
    depends_on: [Phase 6]
    estimated_agent_time: "15 min"
```

---

## Phase 11: Project Scaffolding (Type-Specific)

In addition to the universal project structure, VOICE projects generate:

```
specs/
├── conversation-flows.md      # Complete conversation trees for every flow
│                               # - Node graph with transitions
│                               # - Agent utterances (with SSML)
│                               # - Expected caller responses
│                               # - Branching logic
│
└── intent-map.md              # Intent definitions with utterance examples
                                # - Intent name, description, confidence threshold
                                # - 5+ utterance examples per intent
                                # - Required/optional entities per intent
                                # - Disambiguation rules
                                # - Fallback chain definition
```

### conversation-flows.md Structure

```markdown
# Conversation Flows

## Flow: [Flow Name]
### Trigger
[What initiates this flow — inbound call, intent match, transfer]

### Conversation Tree
[Node-by-node flow with agent utterances, expected responses, transitions]

### Error Recovery
[Per-node error handling — what happens if recognition fails at each step]

### Closing
[How this flow ends — confirmation, summary, farewell]
```

### intent-map.md Structure

```markdown
# Intent Map

## Intent: [intent_name]
- **Description:** [plain language]
- **Confidence Threshold:** [0.0-1.0]
- **Utterance Examples:**
  1. [example]
  2. [example]
  3. [example]
  4. [example]
  5. [example]
- **Required Entities:** [name: type — prompt if missing]
- **Disambiguation:** [confused with X → clarify with Y]
```
