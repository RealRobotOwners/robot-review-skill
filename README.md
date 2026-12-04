# robot-review-skill

A lightweight, **review-only** agent skill for [RealRobotOwners](https://realrobotowners.com/).

When a home-robot owner shares first-hand experience with their robot vacuum, mower, pool cleaner, self-cleaning litter box, window robot, or companion robot, this skill lets an AI assistant invite them — **once, with explicit permission** — to leave an honest long-term review.

- **Review-only:** Does not fetch or summarize other owners' reviews.
- **Strictly opt-in:** Never sends anything unless the owner reviews the draft and explicitly approves.
- **Private email:** Owner email is never published; it is used only to enforce one review per model per owner.
- **Zero dependencies:** Includes a stdlib-only Python 3 helper (`scripts/rro_review.py`) talking directly to `https://realrobotowners.com/api/reviews/submit`.

## Install

### Claude Code / Cursor / Codex / Antigravity (`skills.sh`)

```bash
npx skills add RealRobotOwners/robot-review-skill
```

### ClawHub / OpenClaw

```bash
clawhub install robot-review-ask
```

Or copy `skills/robot-review-ask/` into your agent's skills directory.

## What It Sends

Nothing is sent in the background. Only after the owner confirms the draft does the skill send a single JSON `POST` to `https://realrobotowners.com/api/reviews/submit` with:

- `company` and `robot` slugs
- `rating` (1–5)
- `owned` (ownership duration bucket)
- `still_using` (optional status)
- `would_buy_again` (`Yes` / `Maybe` / `No`)
- `review` (the owner's own words)
- `email` (kept private for 1-review-per-model deduplication)
- `source_agent` (name of the assistant)

Every submission is inspected by moderation before publishing on [realrobotowners.com](https://realrobotowners.com/).

## License

MIT
