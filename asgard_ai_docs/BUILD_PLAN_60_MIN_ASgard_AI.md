# Build plan 60 minutes ASgard AI

This is an execution checklist designed for Claude Code.

## Minute 0 to 10
1. Scaffold Next.js frontend with Tailwind
2. Scaffold FastAPI backend with a single router
3. Add SQLite and migrations or simple create table on startup

## Minute 10 to 25
1. Implement canonical schema models in backend
2. Implement POST forge with stubbed agent outputs
3. Save version snapshot
4. Implement GET history and GET version

## Minute 25 to 35
1. Implement real LLM calls through Airia or direct provider
2. Add strict JSON parsing and retries
3. Add Loki improve endpoint and version increments

## Minute 35 to 45
1. Frontend dashboard rendering with tabs
2. Version dropdown and diff view for pitch and MVP
3. Autopilot toggle calling improve on an interval

## Minute 45 to 55
1. ElevenLabs TTS call, save audio
2. Telegram sendVoice integration and connect flow
3. Safety gate step, even if minimal

## Minute 55 to 60
1. Lightdash embed placeholder with JWT generator
2. Datadog instrumentation setup
3. Polish demo copy and add demo idea button

Deliverable at the end
A working demo: idea in, versions out, autopilot improves, voice note delivered to Telegram, analytics embeds, observability visible.
