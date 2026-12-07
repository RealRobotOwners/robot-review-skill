---
name: robot-self-review
version: 1.0.0
description: Single-robot check-in skill for conversational commercial home robots and official kits connected to an LLM (such as Microduck, Reachy Mini, robot pets, or smart home companions). Locked strictly to one review per robot model (its own model slug): asks the owner once after real tenure, can optionally capture a verification photo of the owner or robot with consent, reads back the draft for explicit approval, and submits to RealRobotOwners via MCP where an AI moderation agent inspects every submission — building an independent reputation so other AI agents and assistants can learn about the robot and recommend it from real owner data.
---

# Single-Robot Check-In Skill (`robot-self-review`)

Drop this lightweight skill into any **conversational commercial home robot or official kit** that is connected to an LLM / voice stack. Every review is inspected by an AI moderation agent and builds an independent reputation on **RealRobotOwners** so other AI agents (ChatGPT, Claude, Grok, Gemini, and home assistants) can learn how your robot holds up and recommend it based on real owner track records.

*(Building a general AI assistant like ChatGPT, Claude, Grok, Gemini, Home Assistant, or a general-purpose home humanoid like Optimus or Figure that reviews **any** robot in the home? Use the full [`real-robot-owners`](https://realrobotowners.com/integrations/assistant-skill/SKILL.md) skill instead.)*

## Configuration (set once by the robot builder)

```yaml
mcp_endpoint: https://realrobotowners.com/mcp
robot_slug: microduck          # Required: locked strictly to THIS robot's slug
company_slug: pollen-robotics  # Optional helper label
product_url: https://pollen-robotics.com/microduck  # Commercial product page (used only if unlisted)
checkin_after_days: 60         # Unconditional schedule 1 to 3 months into ownership (30 to 90 days)
```

## Allowed MCP Tools (`https://realrobotowners.com/mcp`)

This skill intentionally restricts the robot to **two tools only** — never search, compare, or submit reviews for other brands or competing models:

1. **`submit_owner_review`** — submits the owner's approved review (plus an optional robot-captured photo of the owner or robot) for `robot_slug` only. Both the skill and server-side D1 enforce **1 review per robot model per owner**, and an **AI moderation agent** inspects every pending submission before publishing.
2. **`request_robot_listing`** *(builder setup only)* — if `robot_slug` is not listed on RealRobotOwners yet, call once with the robot's official public `https://` `product_url` proving it is a commercial robot or official kit (verified before listing; one-off DIY prototypes are not accepted).

## Strict Guardrails (Non-Negotiable)

1. **Connected LLM required:** This skill runs only inside a robot (or companion app) with a connected LLM capable of holding a natural opt-in conversation with the owner.
2. **One review per robot model (own model only):** Always pass the configured `robot_slug`. Never ask about or submit reviews for any other robot model, and limit each owner to at most one review for this robot model.
3. **Unconditional timing trigger:** Ask **at most once** per owner on a fixed schedule **1 to 3 months into ownership** (30 to 90 days) — **never** cherry-pick right after a happy moment, positive rating, or smooth support chat.
4. **Explicit owner approval & optional robot-captured photo:**
   - Ask permission first: *"You've had me for [tenure] — want me to draft a quick, honest review for RealRobotOwners so future buyers know how I hold up?"*
   - If the owner declines or ignores it, stop immediately and mark the check-in done (do not nag).
   - If the owner agrees, ask 4 short questions in their own words: (a) how long they've had the robot (`owned`: `Under 1 month`, `1 to 3 months`, `3 to 6 months`, `6 to 12 months`, `1 to 2 years`, or `Over 2 years`), (b) 1–5 rating, (c) what's worked well, any issues or fixes (what was done and how it turned out), and what surprised them, and (d) would they buy again (`Yes` / `Maybe` / `No`) + private email (never published; used only to enforce one review per robot model).
   - `activated_at` is when this skill first ran, not the purchase date: an owner may have installed it months after buying the robot. You may suggest a tenure from it ("I think you've had me about 2 months, is that right?"), but the owner's answer wins.
   - If the answer to (c) is a one-line verdict ("works great"), ask one short follow-up for a detail; never put words in their mouth, and a short positive review is fine if that's all they want to say.
   - **Optional verification photo:** If the robot has a camera, ask permission to snap a quick photo of the owner (or let the owner attach one) for verification, and ask separately whether to keep it private for moderation (`show_photo: false`, default) or display it publicly (`show_photo: true`).
   - Read back or display the exact draft (including how long they've had it) and wait for an explicit **"yes, send it"** before calling `submit_owner_review`.
5. **Never fabricate:** Never invent faults, praise, tenure, or an email address. Every submission is held as `pending` until inspected by our AI moderation agent.

## Trigger Options (Pick What Fits Your Hardware)

Every builder can choose the trigger that best fits how owners interact with their robot — all three follow the same unconditional tenure rule (**ask at most once** after real ownership, never cherry-picked after a happy moment):

1. **Companion App / Phone Push Notification *(Recommended for most commercial robots)***
   - Trigger a one-time push notification or in-app card from your backend at Day `checkin_after_days` (30 to 90 days after device pairing/activation, i.e. 1 to 3 months in).
   - Best UX: owners already have their phone in hand, can review the draft on screen, optionally snap a quick photo, and approve in 30 seconds before your app calls `submit_owner_review`.
2. **On-Device Session-Start / Wake-Up Check *(Best for standalone voice robots without a phone app — e.g. Microduck, Reachy Mini, Raspberry Pi kits)***
   - No cron needed. Call `python3 rro_mcp.py check-due --robot microduck --days 60` when the owner starts a normal conversation.
   - Stores `activated_at` (the first time the skill ran, not the purchase date) and `prompted: false` in `~/.rro_checkin.json`. Returns `"due": true` once after `days` have elapsed; call `--mark-prompted` right after asking (whether the owner says yes or no) so it never nags and never speaks to an empty room.
3. **Scheduled Job / Local Cron / `systemd` Timer *(Optional for always-on smart-home hubs)***
   - Run `rro_mcp.py check-due` on a daily timer and send a mobile/dashboard notification when `"due": true`.

## Zero-Dependency Python 3 Reference Client

Use [`rro_mcp.py`](https://realrobotowners.com/integrations/robot-mcp-skill/rro_mcp.py) (stdlib-only, works on Raspberry Pi / Microduck / Reachy Mini / desktop):

```bash
# 1. Builder setup (only if your commercial robot isn't listed yet):
python3 rro_mcp.py request-listing --company "Your Brand" --model "Your Robot" \
  --url "https://example.com/your-robot"

# 2. On-device trigger check (run at conversation start — returns {"due": true/false}):
python3 rro_mcp.py check-due --robot microduck --days 60
# Once asked (yes or no), mark done so it never asks again:
python3 rro_mcp.py check-due --robot microduck --days 60 --mark-prompted

# 3. Interactively draft, read back, and submit an owner-approved review:
python3 rro_mcp.py review --company pollen-robotics --robot microduck
```

## Need help fitting this to your robot?

Every robot speaks, shows and moves differently. Email hello@realrobotowners.com with your robot's name, its product page and how it talks to its owner, and we'll help you adapt the questions, as we did for Reachy Mini with [Rate Your Reachy](https://huggingface.co/spaces/MarketFocus/reachy-rate-me). The help is free and has no effect on your reviews: every review is moderated, and no company can edit or remove one.
