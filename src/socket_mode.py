from __future__ import annotations

import asyncio
import logging

from slack_bolt.adapter.socket_mode.aiohttp import AsyncSocketModeHandler
from slack_bolt.async_app import AsyncApp

from .config import load_settings
from .slack_payloads import error_payload, success_payload
from .telegram_client import TelegramIntroClient

logger = logging.getLogger("slack_telegram_intro_socket")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

settings = load_settings()
telegram_client = TelegramIntroClient(
    api_id=settings.telegram_api_id,
    api_hash=settings.telegram_api_hash,
    session_string=settings.telegram_session_string,
)

slack_app = AsyncApp(
    token=settings.slack_bot_token,
    signing_secret=settings.slack_signing_secret,
)


def _slack_visibility(default_visibility: str) -> str:
    return "in_channel" if default_visibility == "in_channel" else "ephemeral"


@slack_app.command("/intro")
async def handle_intro_command(ack, body, respond):
    await ack("Creating Telegram intro group...")

    group_name = (body.get("text", "") or "").strip()
    requested_by = body.get("user_name", "unknown")

    if not group_name:
        await respond(
            response_type="ephemeral",
            text="Usage: /intro <group_name>. Example: /intro acme-x-base",
        )
        return

    try:
        result = await telegram_client.create_intro_group(
            group_name=group_name,
            group_description=settings.telegram_group_description,
        )
    except Exception as exc:
        logger.exception("Telegram group creation failed requested_by=%s", requested_by)
        await respond(**error_payload(type(exc).__name__))
        return

    visibility = _slack_visibility(settings.slack_default_response_visibility)
    await respond(**success_payload(result, visibility))


async def start_socket_mode() -> None:
    handler = AsyncSocketModeHandler(slack_app, settings.slack_app_token)
    await handler.start_async()


if __name__ == "__main__":
    asyncio.run(start_socket_mode())
