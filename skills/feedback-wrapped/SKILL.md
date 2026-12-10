---
name: feedback-wrapped
description: "Use when the user asks for their feedback wrapped, a year-end style recap of how they talk to AI, or a shareable story page built from their local Claude Code and Codex history. Runs entirely on their machine and outputs counts only."
---

# Feedback Wrapped

Turns the user's local chat history with Claude Code (`~/.claude/projects`) and Codex (`~/.codex/sessions`) into a Wrapped-style story page styled like a marked-up screenshot: total messages, what kind of person their words say they are, favourite words, catchphrases, what they nitpick, mood meters, punctuation habits, peak hour, easter eggs, a roast written by you, a persona and a shareable recap card.

## Run

Do these steps in order. Steps 2 and 3 are what make it personal, so do not skip them.

1. Build the stats without opening the page:
   ```bash
   python3 scripts/wrapped.py --no-open            # name from git config, language auto-detected
   python3 scripts/wrapped.py --no-open --name Alex --lang en --days 30 --out ~/feedback-wrapped
   ```
2. Read `stats.json` in the output folder. It holds counts only. Look at `role` (what kind of person the words suggest: designer, frontend, backend, data, product, writer or founder), `eggs`, `persona`, `catch`, `words`, `tone`, `hour` and the rage numbers.
3. Write `extra.json` next to it, in the page's language, with lines written for this person:
   ```json
   {"roast": "One or two sentences, max 160 characters, teasing them about their habits. Use their real numbers.",
    "eggs": ["Optional: up to 2 extra easter eggs you spotted in the numbers, max 140 characters each."]}
   ```
   Make it playful, like a friend who knows their job, not mean. Base every claim on a number in `stats.json` and do not invent anything. Lean on their role: tease a designer about pixels, a backend engineer about errors, a PM about users. You may also set `"persona": {"title": ..., "detail": ...}` if you find a sharper title than the one picked.
4. Rebuild with it and open the page:
   ```bash
   python3 scripts/wrapped.py --extra ~/feedback-wrapped/extra.json
   ```

Options: `--name`, `--lang auto|zh|en`, `--days N` (last N days, default all), `--out DIR`, `--no-open`, `--extra FILE`. Needs Python 3 only, no packages, no network. Click or press arrow keys to move, click a progress bar to jump.

## Privacy

- Reads history locally. Nothing is uploaded.
- The output (`index.html`, `stats.json`) contains only counts and keyword labels from a fixed list. It never includes message text, file names, project names or paths.
- Still, tell the user to look through it before sharing, and share screenshots of the recap slide rather than the files if unsure.
- Messages over 1500 characters, tool output, system notices and subagent reports are skipped. File paths, links, code blocks and pasted image markers are stripped before counting.
- `extra.json` must follow the same rule: numbers and playful lines only, never quotes from their messages, file names or project names.

## How the numbers work

- **Role** counts how many messages touch each field's vocabulary (designers: ugly, spacing, fonts; backend: API, deploy, errors…) against a rough reference level, so the top role is the one used most above normal. The `ROLES` table in the script holds the words, the quip and the persona title for each role.
- **Easter eggs** are the 3 most unusual facts from a fixed list: how often they said ugly, bug talk, late-night and weekend messages, their busiest day, thanks, swearing (censored), accusing the AI of lying, asking for plain English, longest daily streak, one-word replies. Each has a threshold, so different people get different eggs. Extra eggs from `extra.json` go first.
- **Favourite words** are single keywords (polish, color, still, spacing). **Catchphrases** are fixed phrases said word for word, shown only if said at least twice.
- Mood meters use keyword matching, so they are for fun. The rage meter is `(nitpicks + 2 × rapid-fire !! + 3 × swearing) ÷ messages × 1000` and only appears when nitpicks run above a typical level.
- The three highest mood meters are picked against rough reference levels, so different people get different dashboards.
- To add words or phrases, edit the `WORDS`, `CATCH` and `NOUNS` lists at the top of `scripts/wrapped.py`. Each entry is `(Chinese label, English label, regex)`.

## When something is off

- Fewer than 50 messages found: the script stops. Check that the user has used Claude Code or Codex on this machine.
- Wrong language: pass `--lang`.
- Screenshots of slides: open `index.html?still#3` to skip animations on slide 3.
