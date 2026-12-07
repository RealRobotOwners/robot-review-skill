# robot-review-skill

Agent skills for [RealRobotOwners](https://realrobotowners.com/), the independent long-term owner review site for home robots (robot vacuums, lawn mowers, pool cleaners, self-cleaning litter boxes, window robots, robot pets and companions). No company can pay to change a rating.

Three skills, one for each kind of builder:

| Skill | For | What it does |
|---|---|---|
| [`real-robot-owners`](skills/real-robot-owners/) | AI assistants (Claude, ChatGPT, Gemini, OpenClaw, Home Assistant) | Shows what AI tells buyers vs. what real long-term owners say about a robot, checks whether other owners hit the same problem, and offers once, with consent, to help the owner submit their own review. |
| [`robot-self-review`](skills/robot-self-review/) | Robot makers building a conversational robot (Microduck, Reachy Mini, robot pets, companions) | Locked to the robot's own model. Asks its owner once, 1 to 3 months in, for an honest review, reads the draft back, and sends it only on an explicit yes. Never looks up other brands. |
| [`robot-review-ask`](skills/robot-review-ask/) | Assistants that only want a light review hook | Review only: invites an owner once to review any listed robot. Does not read or summarize other owners' reviews. |

Building a robot and want help fitting `robot-self-review` to how it talks to its owner? Email hello@realrobotowners.com. The help is free and has no effect on reviews.

All three:
- **Opt-in only:** nothing is sent unless the owner sees the exact draft and says yes.
- **Private email:** the owner's email is never published; it only enforces one review per owner per model.
- **Moderated:** every review is held as pending and checked before it is published.
- **Zero dependencies:** each includes a Python 3 standard-library helper in `scripts/`, so it works without installing anything. `real-robot-owners` uses the MCP server (`https://realrobotowners.com/mcp`, no API key) when it is connected, and its script otherwise.

## Install

### Claude Code / Cursor / Codex / Antigravity (`skills.sh`)

```bash
npx skills add RealRobotOwners/robot-review-skill --skill real-robot-owners
npx skills add RealRobotOwners/robot-review-skill --skill robot-self-review
npx skills add RealRobotOwners/robot-review-skill --skill robot-review-ask
```

### ClawHub / OpenClaw

```bash
clawhub install robot-review-ask
```

Or copy the skill's folder from `skills/` into your agent's skills directory.

## What a review contains

- `company` and `robot` slugs
- `rating` (1–5)
- `owned` (how long they have had it)
- `still_using` (optional status)
- `would_buy_again` (`Yes` / `Maybe` / `No`)
- `review` (the owner's own words)
- `email` (kept private, for one review per model)
- `source_agent` (name of the assistant or robot)

## License

MIT
