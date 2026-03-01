# First Principles Questions — Universal Decomposition

Used in Phase 0 and Phase 1. Expanded question bank with follow-up probes for different user types, project scales, and common patterns.

---

## The 5 Core Decomposition Questions (Phase 0)

### Q1: What is the CORE problem this solves?

**Why:** Users describe solutions ("build me a dashboard"). We need the underlying problem.

**Follow-up probes:**
- "If you could only solve ONE part of this problem, which part would have the biggest impact?"
- "How often does this problem occur? Daily? Weekly? Only in specific situations?"
- "What is the COST of this problem? (time lost, money lost, frustration, missed opportunities)"
- "When did this problem start? Is it getting worse?"

**If answer is too vague:** "Can you describe a specific moment when someone hit this problem? Walk me through what happened."

**If answer is a solution:** "That sounds like a solution. What's the underlying pain that solution addresses?"

### Q2: Who experiences this problem?

**Why:** Identifies the actual stakeholder — often different from who the user THINKS.

**Follow-up probes:**
- "Is the person experiencing the problem the same person who would pay for a solution?"
- "How technically sophisticated are they? Could they solve this themselves with enough time?"
- "Do they KNOW they have this problem, or do they think their current approach is fine?"
- "How many people have this problem? Tens? Hundreds? Thousands?"

**If answer is "everyone":** "Who has it the WORST? Start with the one person who would pay the most to solve this."

### Q3: What exists TODAY that partially solves this?

**Why:** Reveals competitive landscape and baseline expectations. Something always exists, even if it's a spreadsheet.

**Follow-up probes:**
- "What do people currently do instead? (manual process, competitor, workaround, nothing)"
- "What's wrong with the current solution? Why isn't it good enough?"
- "What would switching from the current solution to yours require? (learning curve, data migration)"
- "How much do they currently pay (in time or money) for the current approach?"

**If answer is "nothing exists":** "Nothing? Not even a manual process? A spreadsheet? A Slack channel? An email thread? Something fills this gap, even if poorly."

### Q4: What does SUCCESS look like? (measurable)

**Why:** Forces concrete outcomes. "Happy users" is not measurable. "50 daily active users in 30 days" is.

**Follow-up probes:**
- "In 30 days after launch, what specific number would tell you this is working?"
- "What would your USERS say if this succeeds? What specific words would they use?"
- "Is success measured by adoption (users), engagement (usage), or outcome (results delivered)?"
- "What's the minimum viable success? At what point is this 'good enough' to ship?"

**If answer is subjective:** "Let's make it concrete. Instead of 'users like it,' what would we COUNT? Page views? Completed actions? Revenue?"

### Q5: What would make this a FAILURE? (inversion)

**Why:** Surfaces hidden risks and non-negotiable constraints by thinking backwards.

**Follow-up probes:**
- "What's the most likely reason this project fails?"
- "What would make users try it once and never come back?"
- "What's the hardest technical challenge that could block progress?"
- "Is there a deadline after which this becomes irrelevant?"

**If answer is "nothing could fail":** "Everything can fail. What if the core assumption about user behavior is wrong? What if the technical approach doesn't scale?"

---

## Questions for Different User Types

### Technical Users (developers, engineers)

These users think in systems. Meet them there, but still validate assumptions.

- "Walk me through the request flow you're envisioning."
- "What's your testing strategy? How will you know it works?"
- "What are the performance requirements? (latency, throughput, concurrent users)"
- "What existing code or systems does this need to integrate with?"
- "What's the deployment target? (Vercel, AWS, self-hosted, local)"
- "Which parts are you most uncertain about technically?"

**Watch for:** Technical users often skip business validation. Ask "who uses this and why?" even if they just want to code.

### Non-Technical Users (founders, marketers, operators)

These users think in outcomes. Translate their vision without oversimplifying.

- "Describe a typical day for someone who has this problem. Walk me through their morning."
- "If I gave you a magic wand, what would the ideal solution do?"
- "What's the simplest version that would still be valuable to someone?"
- "How would you explain this to a friend in one sentence?"
- "What's your budget and timeline? When does this absolutely need to work?"
- "Who else needs to be involved in making this happen?"

**Watch for:** Non-technical users often describe solutions from other products. Decompose: "What about [competitor] do you want? The specific feature, or the outcome it delivers?"

### Mixed Teams (technical + non-technical)

- "Who makes the technical decisions? Who makes the product decisions?"
- "What does 'done' look like to each of you?"
- "Where do your priorities differ? Let's surface that now rather than during development."

---

## Questions for Different Project Scales

### Weekend Project (1-2 days)

Optimize for speed. Cut scope aggressively.

- "What's the SINGLE most important feature? If only one thing worked, which one?"
- "Can we use an existing tool and just customize it? (no-code, template, fork)"
- "What's the minimum that would be useful to ONE person?"
- "Can we skip accounts/auth and just make it work for you personally?"

### Multi-Week Project (1-4 weeks)

Balance scope with quality.

- "What ships in Week 1? What can wait for Week 2?"
- "What's the riskiest part to validate early?"
- "Who else needs to be involved? What decisions require their input?"
- "What's the testing strategy? Manual or automated?"

### Enterprise/Complex (months+)

Invest heavily in Phase 0-2. Mistakes here are expensive.

- "What systems does this need to integrate with? Who owns those systems?"
- "What's the compliance/security landscape? (GDPR, HIPAA, SOC2)"
- "What's the decision-making process for approving changes?"
- "Is there an existing architecture this must fit into?"
- "What's the team structure? Who builds, who reviews, who deploys?"
- "What's the migration strategy from the current system?"

---

## "Solution to Problem" Reversal Techniques

Users almost always describe solutions. Here's how to reverse back to problems:

### Pattern: "Build me X"

- "X is a solution. What's the underlying problem X is solving?"
- "If X didn't exist and couldn't be built, how would you solve this problem?"
- "What happens today without X? What's the cost?"

### Pattern: "I want a feature that does Y"

- "What happens right BEFORE someone needs Y? What triggers the need?"
- "What happens right AFTER Y is done? What do they do with the result?"
- "Is Y the only way to achieve that result? What alternatives exist?"

### Pattern: "Like [Competitor] but better"

- "What specifically about [Competitor] doesn't work for your situation?"
- "If [Competitor] added one feature, would you stop wanting to build this?"
- "What does [Competitor]'s ideal customer look like? Is that your customer too?"

### Pattern: "I need a dashboard"

- "What decisions will the dashboard help you make?"
- "What data do you look at most often? How often?"
- "Would email alerts be better than a dashboard for this?"

---

## Red Flags in User Answers

| Red Flag | Translation | Probe |
|----------|------------|-------|
| "It should be better" | No clear criteria | "Better how? Faster? Cheaper? Easier? More accurate?" |
| "Use React with Zustand and TanStack Query" | Solution-fixated | "Those are implementation choices. What problem are we solving?" |
| "It should have X, Y, Z, W, V, U, T..." | Feature-listing | "Which ONE of those, if it worked perfectly, would solve 80% of the problem?" |
| "Like [Competitor] but different" | Unclear differentiation | "What specifically makes the competitor insufficient?" |
| "Everyone needs this" | No target persona | "Who needs it MOST? One specific person." |
| "ASAP" / "Yesterday" | Urgency without scope | "What's the absolute minimum that would help right now?" |
| "It's complicated" | Hasn't decomposed | "Let's break it into pieces. What's the first thing that happens?" |
| "Just make it work" | Frustrated with process | "I understand. Let's spend 3 minutes defining 'work' so we build the right thing." |
| "I'll know it when I see it" | No spec possible | "Let's look at 2-3 examples of things you like. What about each one works?" |
