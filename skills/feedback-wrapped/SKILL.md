---
name: feedback-wrapped
description: "Use when the user asks for their feedback wrapped, a year-end style recap of how they talk to AI, or a shareable story page built from their local Claude Code and Codex history. Runs entirely on their machine and outputs counts only."
---

# Feedback Wrapped

Turns the user's local chat history with Claude Code (`~/.claude/projects`) and Codex (`~/.codex/sessions`) into a Spotify-Wrapped-style story page: favourite words, catchphrases, what they nitpick, mood meters, punctuation habits, peak hour, a persona and a shareable recap poster.

## Run

```bash
python3 scripts/wrapped.py            # name from git config, language auto-detected
python3 scripts/wrapped.py --name Alex --lang en --days 30 --out ~/feedback-wrapped
```

Options: `--name`, `--lang auto|zh|en`, `--days N` (last N days, default all), `--out DIR`, `--no-open`. Needs Python 3 only, no packages. Opens `index.html` in the browser. Click or press arrow keys to move, click a progress bar to jump.

## Privacy

- Reads history locally. Nothing is uploaded.
- The output (`index.html`, `stats.json`) contains only counts and keyword labels from a fixed list. It never includes message text, file names, project names or paths.
- Still, tell the user to look through it before sharing, and share screenshots of the recap slide rather than the files if unsure.
- Messages over 1500 characters, tool output, system notices and subagent reports are skipped.

## How the numbers work

- **Favourite words** are single keywords (polish, color, still, spacing). **Catchphrases** are fixed phrases said word for word, shown only if said at least twice.
- Mood meters use keyword matching, so they are for fun. The rage meter is `(nitpicks + 2 × rapid-fire !! + 3 × swearing) ÷ messages × 1000` and only appears when nitpicks run above a typical level.
- The three highest mood meters are picked against rough reference levels, so different people get different dashboards.
- To add words or phrases, edit the `WORDS`, `CATCH` and `NOUNS` lists at the top of `scripts/wrapped.py`. Each entry is `(Chinese label, English label, regex)`.

## When something is off

- Fewer than 50 messages found: the script stops. Check that the user has used Claude Code or Codex on this machine.
- Wrong language: pass `--lang`.
- Screenshots of slides: open `index.html?still#3` to skip animations on slide 3.
