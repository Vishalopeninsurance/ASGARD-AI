# API spec ASgard AI

Base URL
1. Local: http://localhost:8000
2. Prod: configurable

## Auth
Hackathon mode uses a simple API key header:
X_APP_KEY: value

## Endpoints

### POST /api/project/create
Request
{
  "idea": "string",
  "target_customer": "string optional",
  "stage": "string optional",
  "links": ["string optional"]
}

Response
{
  "project_id": "string",
  "created_at": "iso"
}

### POST /api/forge
Request
{
  "project_id": "string",
  "idea": "string",
  "context": {
    "target_customer": "string optional",
    "stage": "string optional",
    "links": ["string optional"]
  },
  "mode": "hackathon | deep"
}

Response
Returns the Canonical Version Object.

### POST /api/improve
Request
{
  "project_id": "string",
  "base_version": 1,
  "focus": ["problem_clarity", "differentiation", "execution", "market", "production"]
}

Response
Canonical Version Object, incremented version.

### GET /api/history?project_id=...
Response
{
  "project_id": "string",
  "versions": [
    {
      "version": 1,
      "yc_ready_score": 65,
      "created_at": "iso",
      "one_liner": "string",
      "safety_status": "pass | warn | block"
    }
  ]
}

### GET /api/version?project_id=...&version=...
Response
Canonical Version Object.

### GET /api/diff?project_id=...&a=1&b=2
Response
{
  "project_id": "string",
  "a": 1,
  "b": 2,
  "diff": {
    "pitch": {
      "problem": { "from": "string", "to": "string" },
      "solution": { "from": "string", "to": "string" }
    },
    "mvp": {
      "week1": { "from": ["..."], "to": ["..."] }
    }
  }
}

### POST /api/voice_note
Request
{
  "project_id": "string",
  "version": 3,
  "channel": "telegram | whatsapp",
  "destination": {
    "telegram_chat_id": "string optional",
    "whatsapp_to": "string optional"
  },
  "style": "investor | friendly | intense"
}

Response
{
  "status": "sent | blocked | failed",
  "reason": "string optional",
  "message_id": "string optional",
  "audio_url": "string optional"
}

### GET /health
Response
{
  "ok": true
}

## Canonical Version Object
{
  "project_id": "string",
  "version": 1,
  "created_at": "iso",
  "yc_ready_score": 72,
  "score_breakdown": {
    "problem_clarity": 15,
    "differentiation": 14,
    "market_focus": 11,
    "execution_plan": 16,
    "founder_fit": 8,
    "production_readiness": 8
  },
  "one_liner": "string",
  "pitch": {
    "problem": "string",
    "solution": "string",
    "why_now": "string",
    "unfair_advantage": "string"
  },
  "market": {
    "icp": "string",
    "alternatives": ["string"],
    "wedge": "string",
    "tamsom": {
      "tam": "string",
      "sam": "string",
      "som": "string"
    }
  },
  "mvp": {
    "scope": ["string"],
    "week_plan": {
      "week1": ["string"],
      "week2": ["string"]
    },
    "stack": ["string"]
  },
  "yc_answers": {
    "what_are_you_building": "string",
    "who_is_customer": "string",
    "why_you": "string",
    "how_do_you_make_money": "string",
    "who_are_competitors": "string"
  },
  "risks": ["string"],
  "next_actions": ["string"],
  "agent_notes": {
    "thor": "string",
    "freya": "string",
    "tyr": "string",
    "loki": "string"
  },
  "safety": {
    "status": "pass | warn | block",
    "signals": ["string"]
  }
}
