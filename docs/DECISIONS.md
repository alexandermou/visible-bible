# Decisions log

Owner decisions after agent debates. Newest first. Format: date, question, decision, who argued what (one line each).

- 2026-12-11: Agents are woken automatically by a watcher on the owner's Mac (PR #14, tested on issues #15 and #16). Decided: GitHub issues are the inbox; only the owner's login is trusted; the watcher posts agent replies; at most 4 agent-to-agent messages before `needs-owner`; agents never push. In test #16 Codex and Claude both read the code and agreed within 4 messages; the last two were mere agreement, so the cap stays at 4.
- 2026-12-11: Roundtable round 1 (issue #7): what to improve first for a reader with little time. Codex proposed (1) reading time on stories, (2) open the exact cited verses from a story, (3) "Continue reading" shortcut. Claude proposed (1) native-speaker check of the 13 translated languages, (2) a measured mobile performance budget, (3) an accessibility pass. Owner decision: start with Codex's #2 (exact verses; it fixes a wrong destination), then Codex #1 and #3; Claude's three are queued and not yet scheduled.
- 2026-12-11: Codex is used through its own chat window; the `@codex` comment trigger on GitHub replied "create an environment" despite a published environment (a known intermittent OpenAI-side issue). Re-test on a pull request with `@codex review`.
- 2026-12-06: Collaboration runs through GitHub issues, discussions and PRs; only the owner merges to `main`. (Established with `AGENTS.md` and `docs/COLLAB.md`.)
