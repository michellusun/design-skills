# design-skills

Agent skills for design engineering work. They work on any product and read the project's own design system instead of assuming one.

## Skills

| Skill | Use it to |
| --- | --- |
| [`design-review`](skills/design-review/SKILL.md) | Review a UI, page, component or PR. Checks the real running page against the project's design system and general standards, then returns a verdict with prioritized, fixable findings. |

## Install

```bash
npx skills add michellusun/design-skills --skill design-review
```

Or copy `skills/design-review/` into `~/.claude/skills/` (personal) or `.claude/skills/` (one project).

## Use

Ask your agent to review a page, for example "review the campaigns page" or "design review this PR". The skill looks for `DESIGN.md`, tokens or a component library first, opens the page, checks each state, and replies with:

- a one-line verdict
- findings by severity (fix before merge, should fix, nit)
- decisions the author must make
- the same issue on other pages
- what it couldn't check

## Contributing

Keep skills general. No product-specific colours, component names or people. If a rule only applies to one project, it belongs in that project's design system file.
