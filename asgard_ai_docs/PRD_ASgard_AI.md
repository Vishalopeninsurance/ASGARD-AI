# PRD ASgard AI
Date: 2026-02-21

## 1. Product summary
ASgard AI is an autonomous, self improving startup accelerator agent. The user drops in a startup idea and gets a structured, versioned output that looks like something you can submit to YC and actually build. The system keeps improving the startup profile over time, using real time signals and explicit critique loops.

## 2. Problem
Founders do not fail because they cannot build. They fail because they build the wrong thing, pitch it poorly, and ship without production readiness. Early founders lack:
1. A fast reality check
2. A tight MVP plan
3. A strong narrative
4. A loop that keeps improving the plan

## 3. Target users
Primary
1. Hackathon builders
2. First time founders
3. Indie hackers

Secondary
1. Pre seed startups
2. Students applying to accelerators

## 4. Goals
1. Turn a raw idea into a YC ready package in under one minute in demo mode
2. Provide autonomous improvement cycles without manual prompting
3. Use at least three sponsor tools in a meaningful way
4. Deliver voice notes to a real messaging channel
5. Provide a clean dashboard that shows progress over versions

## 5. Non goals
1. Full YC application submission automation
2. Real fundraising outreach automation
3. Building the actual product code for the startup idea

## 6. Core user journey
1. User enters an idea and clicks Forge
2. Odin orchestrates the run and generates Version 1
3. UI shows readiness score, pitch, MVP, YC answers, risks
4. User clicks Autopilot or Improve again
5. Heimdall triggers a new improvement cycle
6. The score and artifacts improve and are saved as Version 2, Version 3, and so on
7. User clicks Send voice note
8. Bragi generates a short voice note script, ElevenLabs produces audio
9. Modulate validates safety, then messaging adapter sends to Telegram or WhatsApp
10. Lightdash embedded dashboard shows readiness trend and run stats

## 7. Feature set

### 7.1 Idea intake
Requirements
1. One multiline input for the idea
2. Optional inputs: target customer, current stage, links
3. A single primary action: Forge

Acceptance criteria
1. Works with one sentence input
2. Produces a complete structured output

### 7.2 YC readiness dashboard
The hero screen. It must render fast and feel real.

Sections
1. Readiness score, large and explicit
2. One liner
3. Pitch block: problem, solution, why now, unfair advantage
4. Market block: ICP, alternatives, wedge
5. MVP block: scope, week plan, stack
6. YC answers block: 3 to 5 answers
7. Risks and unknowns
8. Next actions
9. Agent notes per god

Acceptance criteria
1. Nothing is freeform. Everything is structured.
2. Each section can be copied.

### 7.3 Version history and diff
Requirements
1. Every run creates a version snapshot
2. UI allows selecting versions
3. UI highlights what changed between versions for key fields

Acceptance criteria
1. At least pitch and MVP show diffs

### 7.4 Autopilot loop
Requirements
1. Autopilot toggle
2. When on, Heimdall triggers an improve run on a fixed cadence
3. Autopilot stops if errors exceed threshold or credits are low

Acceptance criteria
1. Demonstrable in 3 minutes
2. Shows automatic new versions

### 7.5 Voice note delivery
Requirements
1. Button to create a voice note that summarizes current version
2. Output audio generated via ElevenLabs
3. Deliver to Telegram, and optionally WhatsApp
4. Log delivery status and store the audio URL

Acceptance criteria
1. Telegram delivery works end to end
2. WhatsApp delivery works if credentials present

### 7.6 Analytics embedding
Requirements
1. Embed a Lightdash dashboard inside the app
2. Dashboard shows readiness trend and run stats

Acceptance criteria
1. Embed URL uses JWT created on backend
2. Dashboard updates as versions change

### 7.7 Observability and ops
Requirements
1. Trace every agent run
2. Log all tool calls and failures
3. Expose a health endpoint

Acceptance criteria
1. Datadog shows spans or logs for runs
2. Errors are searchable by project id

### 7.8 Safety and policy
Requirements
1. Never send unsolicited messages. Only to user owned channels they connected.
2. Prevent sending harmful content in critiques or voice notes
3. Provide a safety status badge for each version

Acceptance criteria
1. If safety check fails, voice note is blocked and UI explains why

## 8. Scoring model
YC readiness score is 0 to 100.

Dimensions and weights
1. Problem clarity 20
2. Differentiation 20
3. Market focus 15
4. Execution plan 20
5. Founder fit assumptions 10
6. Production readiness 15

Score is computed by Odin from agent outputs. The score must include a short justification list.

## 9. Functional requirements list
FR 1 Create project from idea
FR 2 Run agents and return structured output
FR 3 Store versioned artifacts
FR 4 Show version history and diffs
FR 5 Autopilot improvement loop
FR 6 Voice note generation and delivery
FR 7 Embedded analytics
FR 8 Observability and error tracking
FR 9 Safety gating

## 10. Non functional requirements
1. Fast: initial run returns in under 20 seconds in hackathon mode
2. Deterministic JSON: no broken parsing
3. Secure: secrets only on backend
4. Portable: run locally with env vars
5. Demo friendly: graceful fallbacks when a sponsor key is missing

## 11. Launch criteria for hackathon demo
1. Full flow from idea to dashboard
2. Autopilot creates at least one improved version live
3. Lightdash embed loads
4. Telegram voice note sends
5. Datadog shows trace or log for at least one run
