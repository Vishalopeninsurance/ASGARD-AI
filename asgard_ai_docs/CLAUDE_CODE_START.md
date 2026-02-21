# Claude Code start file for ASgard AI

You are building a full stack app called ASgard AI. Follow these instructions precisely.

## Hard constraints
1. Must run locally
2. Must not break JSON parsing
3. Must store version history
4. Must send a Telegram voice message using ElevenLabs generated audio
5. Must embed a Lightdash dashboard using a backend generated JWT
6. Must add Datadog tracing to backend

## Tech choices
Frontend: Next.js with TypeScript, Tailwind, fetch API calls
Backend: FastAPI with Pydantic, SQLite

## Build order
1. Backend canonical schema and persistence
2. Forge and improve endpoints
3. Frontend UI rendering of canonical object
4. Autopilot loop
5. ElevenLabs plus Telegram voice note delivery
6. Lightdash embed with JWT
7. Datadog tracing

## Output format required
When you generate code, always provide file paths and full file contents.

## Definition of done
1. I can run backend and frontend
2. I can paste an idea and see a readiness dashboard
3. I can click Improve again and it makes a new version
4. Autopilot creates a new version without manual action
5. I can click Send voice note and receive it on Telegram
6. Analytics tab shows a Lightdash embed
