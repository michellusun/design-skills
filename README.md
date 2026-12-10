# design-skills

Agent skills for design engineering work. They work on any product.

| Skill | Use it to |
| --- | --- |
| [`design-review`](skills/design-review/SKILL.md) | Review a UI, page, component or PR against the project's design system and general standards, with prioritized, fixable findings. |
| [`feedback-wrapped`](skills/feedback-wrapped/SKILL.md) | Turn your local Claude Code and Codex history into a Wrapped-style story page: what kind of person your words say you are, your catchphrases, easter eggs from your own numbers and a roast written for you. Local only, counts only. |

## Feedback Wrapped

How do you actually talk to your AI? It counts your local Claude Code and Codex history and tells you: what kind of person your words say you are, your catchphrase, what you nitpick most, when you get heated, a few easter eggs from your own numbers, and a roast your agent writes just for you. Chinese and English.

<p>
<img src="docs/feedback-wrapped/role.png" width="24%" alt="To your AI, you are a designer">
<img src="docs/feedback-wrapped/catchphrase.png" width="24%" alt="Your catchphrase is polish it again">
<img src="docs/feedback-wrapped/easter-eggs.png" width="24%" alt="Easter eggs and a roast from your AI">
<img src="docs/feedback-wrapped/recap.png" width="24%" alt="Recap card">
</p>

Everything runs on your machine with plain Python. The page holds counts and fixed keyword labels only, never your messages, file names or projects.

## Install

```bash
npx skills add michellusun/design-skills --skill design-review
npx skills add michellusun/design-skills --skill feedback-wrapped
```

Then ask your agent for "my feedback wrapped".

Or copy a folder from `skills/` into `~/.claude/skills/` (personal) or `.claude/skills/` (one project).

## Contributing

Keep skills general. No product-specific colours, component names or people.
