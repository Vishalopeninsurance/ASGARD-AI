# Sponsor integrations ASgard AI

This file is written to help you implement sponsor tools fast.

## 1. Airia
Goal
Use Airia as the orchestration layer or as an AI gateway with constraints.

Fast path
1. Install Airia Python SDK
2. Create an Airia pipeline or call a gateway model
3. Log correlation id per run

Extra credit
Use Airia Agent Constraints to prevent tool misuse and enforce messaging allowlists.

MCP extension
If you want, expose your own tools as an MCP server and let Airia discover them.

References
Airia MCP overview: https://airia.mintlify.app/integrations/Tools/mcp
Airia Python SDK: https://pypi.org/project/airia/

## 2. Lightdash
Goal
Show readiness trend over versions.

Fast path
1. Create a dashboard in Lightdash reading from your versions table
2. Enable embedding, generate an embed secret
3. Backend signs a JWT and frontend embeds the dashboard

Reference
Embedding docs: https://docs.lightdash.com/references/iframe-embedding

## 3. Datadog
Goal
Prove autonomy with real observability.

Fast path
1. Add ddtrace to FastAPI
2. Wrap each agent call in a span
3. Tag spans with project_id and version
4. Send logs with same correlation id

Reference
OpenTelemetry Logs API support: https://docs.datadoghq.com/opentelemetry/instrument/dd_sdks/api_support/

## 4. Modulate
Goal
Safety gate and moderation narrative.

Fast path
1. Run a safety check step before sending voice notes
2. Store result in version.safety

Suggested demo
1. Loki generates an aggressive critique
2. Modulate flags it if it crosses a threshold
3. UI shows blocked or warned status

Reference
ToxMod SDK docs index: https://sdk-docs.modulate.ai/

## 5. ElevenLabs
Goal
Generate the voice note audio.

Fast path
1. Use TTS HTTP or WebSocket
2. Save MP3
3. Convert to OGG Opus for Telegram voice messages
4. For WhatsApp via Twilio, host MP3 publicly and send as MediaUrl

References
WebSockets endpoint: https://elevenlabs-sdk.mintlify.app/api-reference/websockets
Twilio cookbook: https://elevenlabs.io/docs/developers/guides/cookbooks/text-to-speech/twilio
