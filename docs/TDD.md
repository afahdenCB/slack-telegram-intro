# Technical Design Document (TDD)

## Project
telegram-intro-helper

## Owner
Anthony Fahden

## Version
v0.1

## Objective
Implement a Slack Socket Mode worker that handles `/intro` commands and automates Telegram intro group creation with correct default settings.

## Architecture Overview
- **Slack App**: receives slash command `/intro`.
- **Socket Mode Worker (Python)**: listens for slash command events via websocket.
- **Telegram Integration (Telethon / MTProto)**: creates group, configures history visibility, exports invite link.
- **Secrets**: Slack and Telegram credentials stored in approved secret storage.

## Runtime Components
- `src/socket_mode.py`: Slack command listener and handler.
- `src/telegram_client.py`: Telegram group creation and invite link logic.
- `src/config.py`: environment and secret loading.
- `src/slack_payloads.py`: Slack response payload formatting.
- `scripts/generate_telegram_session.py`: one-time generation of Telegram session string.

## Command Flow
1. User runs `/intro <group_name>` in Slack.
2. Slack sends command event to Socket Mode worker.
3. Worker validates input.
4. Worker calls Telegram client to:
   - create a new group
   - set pre-history hidden to `false` (history visible)
   - export invite link
5. Worker responds to Slack with success payload (group title + link + metadata) or error payload.

## Data Handling
- Input: Slack command text and operator identity metadata.
- Output: Telegram invite link and status message.
- Sensitive data:
  - `SLACK_SIGNING_SECRET`
  - `SLACK_BOT_TOKEN`
  - `SLACK_APP_TOKEN`
  - `TELEGRAM_API_ID`
  - `TELEGRAM_API_HASH`
  - `TELEGRAM_SESSION_STRING`

## Security Considerations
- Least privilege Slack scope (`commands`).
- No secrets committed to source control.
- Use write-only secret storage for production.
- No plaintext sensitive credentials in logs.
- Internal operational tool, non-customer-facing.

## Reliability and Error Handling
- Graceful response for invalid command input.
- Telegram API errors surfaced to user with generic safe message.
- Known benign Telegram state (`ChatNotModifiedError`) is handled as non-fatal.
- Future improvement: retry/backoff on transient Telegram errors (e.g., flood waits).

## Deployment Model
- Socket Mode worker must run continuously in approved always-on environment.
- Local developer run:
  - `python -m src.socket_mode`
- Production run:
  - same entrypoint with production secret injection and process supervision.

## Monitoring and Operations
- Application logs for command success/failure.
- Health and process supervision handled by hosting platform.
- Future improvement: alerting on repeated command failures.

## Testing Strategy
- Unit-level checks for command parsing and payload formatting.
- Integration test in approved Slack workspace with test command.
- End-to-end smoke test:
  1. run `/intro test-group`
  2. confirm Telegram group is created
  3. confirm invite link returned
  4. confirm history visibility behavior is correct

## Open Items / Future Enhancements
- Idempotency guard for duplicate command submissions.
- Structured audit event stream (non-sensitive fields only).
- Operator controls for optional naming templates and access controls.
