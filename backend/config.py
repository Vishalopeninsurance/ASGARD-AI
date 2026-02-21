from __future__ import annotations

from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: str = "dev"
    app_key: str = "dev_key_change_me"

    # Supabase
    supabase_url: Optional[str] = None
    supabase_anon_key: Optional[str] = None
    supabase_service_role_key: Optional[str] = None

    # LLM
    llm_provider: str = "anthropic"
    airia_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    # Lightdash (connects to Supabase Postgres directly)
    lightdash_host: str = "https://app.lightdash.cloud"
    lightdash_project_uuid: Optional[str] = None
    lightdash_dashboard_uuid: Optional[str] = None
    lightdash_embed_secret: Optional[str] = None

    # ElevenLabs
    elevenlabs_api_key: Optional[str] = None
    elevenlabs_voice_id: Optional[str] = None
    elevenlabs_model_id: str = "eleven_multilingual_v2"

    # Braintrust (LLM eval & observability)
    braintrust_api_key: Optional[str] = None
    braintrust_project: str = "asgard-ai"

    # Modulate Velma-2 (Speech-to-Text)
    modulate_api_key: Optional[str] = None

    # Telegram
    telegram_bot_token: Optional[str] = None
    telegram_default_chat_id: Optional[str] = None

    # Twilio WhatsApp (optional)
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_whatsapp_from: str = "whatsapp:+14155238886"

    @property
    def has_supabase(self) -> bool:
        return bool(self.supabase_url and self.supabase_anon_key)

    @property
    def has_elevenlabs(self) -> bool:
        return bool(self.elevenlabs_api_key and self.elevenlabs_voice_id)

    @property
    def has_telegram(self) -> bool:
        return bool(self.telegram_bot_token)

    @property
    def has_modulate(self) -> bool:
        return bool(self.modulate_api_key)

    @property
    def has_lightdash(self) -> bool:
        return bool(self.lightdash_project_uuid and self.lightdash_dashboard_uuid)

    @property
    def has_lightdash_embed(self) -> bool:
        return bool(self.lightdash_embed_secret and self.lightdash_dashboard_uuid)

    @property
    def has_braintrust(self) -> bool:
        return bool(self.braintrust_api_key)

    @property
    def has_whatsapp(self) -> bool:
        return bool(self.twilio_account_sid and self.twilio_auth_token)


settings = Settings()
