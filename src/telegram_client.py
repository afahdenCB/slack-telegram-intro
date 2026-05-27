from __future__ import annotations

import re
from dataclasses import dataclass

from telethon import TelegramClient, functions
from telethon.errors import ChatNotModifiedError
from telethon.sessions import StringSession


def normalize_group_name(raw_name: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw_name.strip())
    if not cleaned:
        raise ValueError("Group name is required. Example: /intro acme-x-base")
    if len(cleaned) > 120:
        cleaned = cleaned[:120].rstrip()
    return cleaned


@dataclass
class TelegramGroupResult:
    group_id: int
    group_title: str
    invite_link: str
    history_visible_to_new_members: bool


class TelegramIntroClient:
    def __init__(self, api_id: int, api_hash: str, session_string: str) -> None:
        self._api_id = api_id
        self._api_hash = api_hash
        self._session_string = session_string

    def _build_client(self) -> TelegramClient:
        return TelegramClient(
            StringSession(self._session_string),
            self._api_id,
            self._api_hash,
        )

    async def create_intro_group(
        self,
        group_name: str,
        group_description: str,
    ) -> TelegramGroupResult:
        title = normalize_group_name(group_name)
        about = group_description.strip()

        async with self._build_client() as client:
            create_result = await client(
                functions.channels.CreateChannelRequest(
                    title=title,
                    about=about,
                    megagroup=True,
                )
            )

            if not create_result.chats:
                raise RuntimeError("Telegram returned no chat after creation.")

            chat = create_result.chats[0]
            input_channel = await client.get_input_entity(chat)

            # False => history remains visible to new members.
            try:
                await client(
                    functions.channels.TogglePreHistoryHiddenRequest(
                        channel=input_channel,
                        enabled=False,
                    )
                )
            except ChatNotModifiedError:
                # Some newly created groups already default to visible history.
                pass

            invite = await client(functions.messages.ExportChatInviteRequest(peer=input_channel))
            invite_link = getattr(invite, "link", "")
            if not invite_link:
                raise RuntimeError("Unable to generate Telegram invite link.")

            return TelegramGroupResult(
                group_id=chat.id,
                group_title=chat.title,
                invite_link=invite_link,
                history_visible_to_new_members=True,
            )
