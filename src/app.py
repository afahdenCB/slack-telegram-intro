from __future__ import annotations

import logging
from urllib.parse import parse_qs

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .config import load_settings
from .slack_payloads import error_payload, success_payload
from .slack_auth import verify_slack_signature
from .telegram_client import TelegramIntroClient

logger = logging.getLogger("slack_telegram_intro")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

settings = load_settings()
telegram_client = TelegramIntroClient(
    api_id=settings.telegram_api_id,
    api_hash=settings.telegram_api_hash,
    session_string=settings.telegram_session_string,
)

app = FastAPI(title="Slack Telegram Intro Service")


def _slack_visibility(default_visibility: str) -> str:
    return "in_channel" if default_visibility == "in_channel" else "ephemeral"


@app.get("/healthz")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/slack/intro")
async def slack_intro(request: Request) -> JSONResponse:
    body = await request.body()

    timestamp = request.headers.get("X-Slack-Request-Timestamp")
    signature = request.headers.get("X-Slack-Signature")
    if not verify_slack_signature(settings.slack_signing_secret, timestamp, signature, body):
        raise HTTPException(status_code=401, detail="Invalid Slack signature.")

    form = parse_qs(body.decode("utf-8"))
    group_name = (form.get("text", [""])[0] or "").strip()
    requested_by = (form.get("user_name", ["unknown"])[0] or "unknown").strip()

    if not group_name:
        return JSONResponse(
            status_code=200,
            content={
                "response_type": "ephemeral",
                "text": "Usage: /intro <group_name>. Example: /intro acme-x-base",
            },
        )

    logger.info("Creating intro group requested_by=%s", requested_by)

    try:
        result = await telegram_client.create_intro_group(
            group_name=group_name,
            group_description=settings.telegram_group_description,
        )
    except Exception as exc:
        logger.exception("Telegram group creation failed requested_by=%s", requested_by)
        return JSONResponse(
            status_code=200,
            content=error_payload(type(exc).__name__),
        )

    visibility = _slack_visibility(settings.slack_default_response_visibility)

    return JSONResponse(
        status_code=200,
        content=success_payload(result, visibility),
    )
