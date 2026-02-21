# ASgard AI

Build a self improving multi agent system that turns any startup idea into a YC ready, production ready plan, with live analytics and voice note delivery.

## What you get
1. YC readiness score and breakdown
2. Investor style critique
3. MVP scope and roadmap
4. YC application draft
5. Autopilot improvement loop with version history
6. Voice notes delivered to Telegram and optionally WhatsApp
7. Embedded analytics dashboard
8. Full observability and traces

## Core agents (Norse)
1. Odin: orchestrator and memory keeper
2. Thor: validator and stress tester
3. Freya: market and positioning
4. Tyr: execution plan and MVP
5. Loki: adversarial critic and improvement driver
6. Heimdall: monitor and autopilot scheduler
7. Bragi: voice script and narration (feeds ElevenLabs)

## Sponsor tools used
1. Airia: orchestration, policy constraints, optional MCP tool gateway
2. Lightdash: embedded analytics dashboard (JWT based embed)
3. Datadog: traces, logs, runtime monitoring, incident workflow hooks
4. Modulate: safety and toxicity checks on outgoing voice notes and critiques
5. ElevenLabs: text to speech for voice notes

## Repo layout suggestion
/frontend  Next.js app
/backend   FastAPI service
/docs      this folder
