from __future__ import annotations

import os

from telethon import TelegramClient
from telethon.sessions import StringSession


def main() -> None:
    api_id = int(os.environ["TELEGRAM_API_ID"])
    api_hash = os.environ["TELEGRAM_API_HASH"]

    with TelegramClient(StringSession(), api_id, api_hash) as client:
        print("\nGenerated TELEGRAM_SESSION_STRING:\n")
        print(client.session.save())
        print("\nStore this in your secrets manager. Do not commit it.\n")


if __name__ == "__main__":
    main()
