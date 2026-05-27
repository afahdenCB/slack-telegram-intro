# Product Requirements Document (PRD)

## Project
telegram-intro-helper

## Owner
Anthony Fahden

## Version
v0.1

## Problem Statement
Creating Telegram intro groups for partner onboarding is currently a repetitive manual process. The workflow requires creating a new Telegram group, configuring group history visibility for new members, generating an invite link, and sharing the link. This costs time and introduces setup inconsistency.

## Goal
Provide a Slack slash command (`/intro`) that automates Telegram intro group creation and returns a ready-to-share invite link.

## Primary Users
- Internal Coinbase partnership/business development team members coordinating partner intros.

## User Story
As an internal operator, I want to run `/intro <group_name>` in Slack so a Telegram intro group is created with correct defaults and I immediately receive the invite link.

## Scope (v0)
- Accept `/intro <group_name>` command in Slack.
- Create a new Telegram group for introductions.
- Enforce history visibility for new members.
- Generate an invite link.
- Return success or error response back in Slack.

## Out of Scope (v0)
- Customer-facing workflows.
- Payments, trading, fund movement, or transaction signing.
- Workflow orchestration beyond this one slash command.
- Multi-workspace/org-level Slack distribution automation.

## Functional Requirements
1. User can invoke `/intro <group_name>` in Slack.
2. System validates command input.
3. System creates Telegram group with requested name.
4. System ensures history is visible to new members.
5. System exports and returns an invite link.
6. System returns clear error messaging on failure.

## Non-Functional Requirements
- Secrets are stored in approved secret management (not in source code).
- Slack app uses least-privilege scope (`commands`).
- Service is reliable enough for daily operational usage.
- Logs do not include sensitive credentials.

## Success Criteria
- Slash command successfully creates Telegram intro groups in production workflow.
- End-to-end execution time is acceptable for operator workflow (target: seconds, not minutes).
- Manual setup steps are reduced from multiple UI actions to one command.

## Risks and Mitigations
- **Slack install/approval delays**: complete IT/security approval flow early.
- **External dependency reliability (Telegram)**: add retries and operator-friendly errors.
- **Credential leakage risk**: enforce secret storage and rotation practices.

## Dependencies
- Slack app approval and installation in target workspace.
- Telegram API credentials and admin session.
- Always-on runtime for Socket Mode worker.

## Launch Plan
1. Validate in internal test flow.
2. Complete security and IT install approvals.
3. Deploy always-on worker with production secrets.
4. Run production smoke test with `/intro`.
