# Slack Telegram Intro Automation

Creates Telegram intro groups from a Slack slash command.

## What this service does

- Handles Slack slash command `/intro` using Socket Mode (no public URL needed).
- Creates a Telegram **new group** (supergroup) via MTProto user session.
- Forces `history visible to new members`.
- Returns invite link to Slack.

## Project structure

- `src/socket_mode.py`: Socket Mode slash-command runner (`/intro`).
- `src/app.py`: optional HTTP endpoint variant.
- `src/slack_auth.py`: Slack signature verification.
- `src/telegram_client.py`: Telegram create-group and invite logic.
- `src/config.py`: Environment settings.
- `scripts/generate_telegram_session.py`: helper to generate `TELEGRAM_SESSION_STRING`.

## Prerequisites

- Python 3.11+
- Slack app with `/intro` slash command in Sandbox
- Slack bot token (`xoxb-...`) and app token (`xapp-...` with `connections:write`)
- Telegram API credentials (`api_id`, `api_hash`)
- Telegram admin account session string

## Setup

1. Create environment and install dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy env template:

   ```bash
   cp .env.example .env
   ```

3. Generate Telegram session string:

   ```bash
   export TELEGRAM_API_ID=your_api_id
   export TELEGRAM_API_HASH=your_api_hash
   python scripts/generate_telegram_session.py
   ```

4. Put generated `TELEGRAM_SESSION_STRING` into `.env`.

5. Add Slack values into `.env`:

   - `SLACK_SIGNING_SECRET`
   - `SLACK_BOT_TOKEN`
   - `SLACK_APP_TOKEN`

## Run locally (Socket Mode)

```bash
python -m src.socket_mode
```

This opens a websocket to Slack and listens for `/intro` commands directly.

## Optional HTTP mode

```bash
uvicorn src.app:app --host 0.0.0.0 --port 8080 --reload
```

Health check:

```bash
curl http://localhost:8080/healthz
```

## Slack slash command config (Socket Mode)

- Command: `/intro`
- Enable Socket Mode in the Slack app settings.
- Create app-level token with `connections:write`.
- Request URL value is ignored while using Socket Mode.

Example command:

```text
/intro acme-x-base
```

## Notes

- Slack requires a response quickly. If Telegram latency is high, move to an async response flow using `response_url`.
- Do not log or commit any of:
  - `SLACK_SIGNING_SECRET`
  - `SLACK_BOT_TOKEN`
  - `SLACK_APP_TOKEN`
  - `TELEGRAM_SESSION_STRING`
  - API keys/tokens
