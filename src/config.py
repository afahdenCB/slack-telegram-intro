from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    app_env: str
    host: str
    port: int
    slack_signing_secret: str
    slack_bot_token: str
    slack_app_token: str
    telegram_api_id: int
    telegram_api_hash: str
    telegram_session_string: str
    telegram_group_description: str
    slack_default_response_visibility: str


def load_settings() -> Settings:
    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8080")),
        slack_signing_secret=_require("SLACK_SIGNING_SECRET"),
        slack_bot_token=_require("SLACK_BOT_TOKEN"),
        slack_app_token=_require("SLACK_APP_TOKEN"),
        telegram_api_id=int(_require("TELEGRAM_API_ID")),
        telegram_api_hash=_require("TELEGRAM_API_HASH"),
        telegram_session_string=_require("TELEGRAM_SESSION_STRING"),
        telegram_group_description=os.getenv(
            "TELEGRAM_GROUP_DESCRIPTION", "Partner intro group"
        ).strip(),
        slack_default_response_visibility=os.getenv(
            "SLACK_DEFAULT_RESPONSE_VISIBILITY", "ephemeral"
        ).strip(),
    )
