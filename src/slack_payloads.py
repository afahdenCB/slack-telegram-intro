from __future__ import annotations

from datetime import datetime, timezone

from .telegram_client import TelegramGroupResult


def success_payload(result: TelegramGroupResult, visibility: str) -> dict:
    created_at = datetime.now(timezone.utc).isoformat()
    return {
        "response_type": visibility,
        "text": (
            f"Telegram intro group created: *{result.group_title}*\n"
            f"Invite link: {result.invite_link}"
        ),
        "attachments": [
            {
                "text": (
                    f"History visible to new members: "
                    f"{'yes' if result.history_visible_to_new_members else 'no'}\n"
                    f"Created at (UTC): {created_at}\n"
                    f"Group ID: {result.group_id}"
                )
            }
        ],
    }


def error_payload(error_type: str) -> dict:
    return {
        "response_type": "ephemeral",
        "text": "Could not create Telegram intro group right now. Please retry in a few minutes.",
        "attachments": [{"text": f"Error type: {error_type}"}],
    }
