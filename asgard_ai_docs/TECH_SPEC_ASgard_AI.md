# Technical spec ASgard AI

## 1. Architecture
Frontend
1. Next.js app
2. Calls backend for runs, history, diffs
3. Embeds Lightdash dashboard via iframe or React SDK
4. Autopilot timer

Backend
1. FastAPI service
2. Agent runtime and orchestration layer
3. Persistence: SQLite
4. File store for audio: local disk in dev, S3 compatible in prod
5. Messaging adapters: Telegram, WhatsApp via Twilio

External
1. Airia gateway or pipelines for agent execution
2. ElevenLabs for audio generation
3. Modulate for safety checks
4. Datadog for traces and logs
5. Lightdash for embedded analytics

## 2. Key components

### 2.1 Orchestrator
Module: odin.py
Responsibilities
1. Validate inputs
2. Kick off agent calls in parallel
3. Merge results into canonical schema
4. Compute score
5. Persist version snapshot

### 2.2 Agent modules
thor.py  validator
freya.py market and positioning
tyr.py   MVP and roadmap
loki.py  critique and improvement
bragi.py voice note script
heimdall.py autopilot scheduler and monitor

Each agent returns strict JSON.

### 2.3 Storage
SQLite tables
1. projects
2. versions
3. messages
4. tool_events

Audio files stored with a content addressable path based on project id and version.

### 2.4 Sponsor integrations
Airia
1. Option A: run the entire pipeline in Airia and call via Airia Python SDK
2. Option B: use Airia as a gateway to Anthropic and OpenAI, plus constraints

Lightdash
1. Backend generates JWT
2. Frontend embeds dashboard

Datadog
1. ddtrace instrumentation on FastAPI
2. Log correlation id as project id and version

Modulate
1. Safety gate on outgoing voice note text and audio metadata
2. Store safety result and display badge

ElevenLabs
1. Text to speech to MP3
2. Convert to OGG Opus for Telegram voice messages

## 3. Execution sequence

Forge
1. POST forge
2. Odin runs Thor, Freya, Tyr, Loki in parallel
3. Odin merges results and stores version
4. Return payload

Improve
1. POST improve
2. Loki and Freya focus on improving weak dimensions
3. Odin recomputes score and stores new version

Voice note
1. POST voice_note
2. Bragi creates a short script from current version
3. ElevenLabs generates audio
4. Modulate checks safety
5. Messaging adapter sends voice or audio

## 4. Fallback strategy
If a sponsor key is missing
1. Airia: fall back to direct Anthropic or OpenAI client
2. Lightdash: hide embed and show a placeholder analytics card
3. Modulate: fall back to lightweight text moderation
4. Datadog: still log locally
5. WhatsApp: hide option, keep Telegram

This ensures demo does not fail.

## 5. Security
1. Secrets never sent to frontend
2. Webhook endpoints validate signatures where applicable
3. Rate limit voice note delivery
4. Allowlist recipient chat ids and phone numbers per project
