# IMPOSSIBLE.md — what Claude tried on The Visible Bible and could not do (yet)

Method: Addy Osmani, "Your Ambition is your Agent's Bottleneck" (X article, 2026-12-02/04, https://x.com/addyosmani/status/2128026328871952420). Keep an IMPOSSIBLE.md: what the agent tried and failed at, with the task, the prompt, the context and the check that failed. Models change every few months, so **rerun the list whenever the model changes**; many "impossible" things are only underspecified, so each rerun should also try a better input and a better check. When someone asks "can AI really do this?", the answer is this list and how it shrinks over time.

Last updated: 2026-12-05. Model used so far: Claude Sonnet 5.5 (claude.ai mobile app + Claude Code harness).

## How to use this file

1. When a task stops, a check still fails after the last try, or a workaround is needed, add an entry **before** moving on. Never delete an entry; change its Status and add a dated line.
2. Entry fields: **Task · Prompt/ask · Context · Failed check (what it showed) · Model · Date · Why (real limit / underspecified / environment) · Workaround · Retry plan · Lesson · Status**.
3. Status values: `OPEN` (still impossible), `WORKAROUND` (works with a trick), `SOLVED` (fixed properly), `PARKED` (needs a new model/tool/person), `BY DESIGN` (decision, not a limit).
4. On each new model or tool release, rerun every `OPEN`/`PARKED` entry with a sharper prompt and a concrete check; record the result under the entry.
5. Classify the cause: **Real** (model/tool cannot), **Inherited** (a rule or environment limit), **Verification** (we had no way to check), **Underspecified** (the ask was vague). Most entries below are not Real.

## Standing rules (from mistakes, not capability limits)

| Rule | Origin |
|---|---|
| Publish to the artifact first; never push to GitHub until Alex writes "push". A request to *do* something is not permission to *push* it. | 2026-12-05: a push after "do it for other languages" was correctly blocked. |
| After each change say whether GitHub is untouched, then ask "push?". | Keeps the two copies from drifting. |
| External services/setup steps always come with a direct link; domain written "VisibleBible.org"; mobile replies short. | Alex's preferences. |
| Never say "no record" of something Alex says he did; check the project first. | Urfa visit lived in a voice chat my notes lacked. |
| Say every time that translations are Claude's own and need a native-speaker pass. | Quality cannot be verified by Claude. |
| After resuming a session, re-check repo state, live tags and artifact version before acting. | Old tool results are placeholders. |

---

## Entries

### 1. Verify translation quality in 13 languages — PARKED (Verification)
- **Task:** daily stories, stories page, infographic and card text in fr, es, pt, it, de, tr, sw, ru, el, ja, ko, he, ar.
- **Failed check:** no automatic check can confirm idiom, name spelling or register; only link-matching and layout were testable.
- **Why:** Verification gap, not a generation failure.
- **Workaround:** Claude-written text with per-language name overrides (`ZN`) and aliases (`al`); link counts and screenshots checked.
- **Retry plan:** ask a native reader per language (priority: he `ו-~1,200`, ar, tr, el, sw, ja, ko); or a second model pass with a "find unnatural phrasing" prompt on each file.
- **Lesson:** ship with an explicit "needs native review" note.

### 2. Simplified → Traditional Chinese in the browser — SOLVED
- **Failed check:** client `cv` converter left about half the output Simplified.
- **Fix:** generate `data/zht/*` offline with OpenCC `s2twp`, hand-fix (希伯崙, 比哈希錄), load directly.
- **Lesson:** don't convert at runtime when a proper offline dictionary exists. Traditional card wording is still Claude's conversion of Alex's Simplified text.

### 3. Click handlers on place names inside the Claude app — WORKAROUND (Inherited)
- **Failed check:** tapping place names in story text did nothing.
- **Fix:** real `<a href>` anchors.
- **Retry plan:** re-test span handlers if the app's embedded viewer changes.

### 4. Apple Maps for ancient places — BY DESIGN
- **Why:** Apple Maps lacks many ancient and small places. Decision 2026-12: Google only; menu item removed. Do not re-add.

### 5. Where was Ur of the Chaldees? — OPEN (scholarly uncertainty)
- **Facts:** Britannica and Wikipedia place it at Tell el-Muqayyar, Iraq; Urfa (Turkey) is a traditional rival. Data entry 322 = Iraq with the note "Urfa in Turkey is a traditional rival" (`q:1`).
- **Lesson:** don't flip on a single source; keep the uncertainty note.

### 6. Map label clipping for long Chinese names — SOLVED
- **Fix:** use the first alias (`nm2`) for zh/zht labels.

### 7. Name linking in inflected / no-boundary languages — WORKAROUND
- **Failed check:** `lk2.py <lang>` showed names unlinked or linked with suffixes (Greek `Δαμασκό`, Turkish "Tarsuslu"/"Gatlı", German "Jesu", "Potifar", French "Bethléem").
- **Fix:** aliases for inflected forms, `STX()` per-language config (`nb:1` for ja/ko/he/ar/zh/zht; `sfx` 2–3 for ru/el/tr/de/sw).
- **Retry plan:** he/ar have no word boundaries, so short names may over-match; review with a native reader.

### 8. Right-to-left infographic underlines — OPEN
- **Failed check:** per-name underlines in he/ar canvas text could not be drawn reliably with right-aligned joined text.
- **Workaround:** skip underlines for he/ar.
- **Retry plan:** try measuring segments with `Intl.Segmenter` plus bidi-aware runs, or render via SVG instead of canvas.

### 9. Search selector showed "undefined" in all non-English languages — SOLVED
- **Cause:** labels read from a table that only had the keys in English form.
- **Fix:** read the localized menu text (`#menu [data-i=n3]`) with English fallback.
- **Lesson:** after any i18n refactor test every labelled control in every language (en, zh, fr, ja, ar at minimum). Add this as a standing check.

### 10. WeChat share card: repeated title, cramped text — SOLVED
- **Fix:** descriptions start with the numbers (no brand), "~" for "about" and "&" for "and" (not zh/ja/ar), centered image text, zh title "看得见的圣经：通过故事与视觉化探索圣经".
- **Lesson:** preview the card in the real chat app (Alex's screenshot was the only reliable check).

### 11. Forcing WeChat/iMessage to refresh a cached preview — OPEN (Inherited)
- **Why:** previews are cached per URL by the messaging app; we cannot purge them.
- **Workaround:** share a fresh link (e.g. with a new query string) to see the new card.

### 12. English `og.png` — OPEN
- **Why:** it's a hand-made image with no generator, so it's still left-aligned unlike the other 15.
- **Retry plan:** add `en` to `tools/lang_cards.py` + `make_og.py`, or recreate the image from the same template.

### 13. Reaching external websites from the shell — OPEN (Inherited)
- **Why:** the workspace allowlist permits only package registries and GitHub. Do not retry with other commands; ask Alex to attach the file instead.

### 14. Downloads from the artifact page — OPEN (Inherited)
- **Why:** the artifact viewer never grants download permission; the publish warning is expected. Use the repo site for downloads.

### 15. Test server dying between turns — WORKAROUND
- **Fix:** restart `cd <dir> && (nohup python3 -m http.server <port> >/dev/null 2>&1 &)` (8767 test copy, 8771 repo). Don't assume it is still up.

### 16. Two diverging copies (artifact vs repo) — WORKAROUND
- **Fix:** three-way `git merge-file -p repo.html base_snapshot.html artifact.html`, check for conflict markers, then `python3 -I tools/build_lang_pages.py`. Single-string edits: exact-match replace with `assert count == 1` on both files. Always snapshot the artifact `index.html` before edits.

### 17. Turkish Old Testament partly untranslated — PARKED
- **Why:** the YTC text (CC BY-ND) has gaps; missing verses show in English. Waiting on a fuller licensed text.

---

## Rerun log

| Date | Model | Entries rerun | Result |
|---|---|---|---|
| (none yet — add a row when a new model or tool ships) | | | |

## Related docs
- `docs` live in the Claude project "Bible Visualization": `claude/bible-seen-site.md` (how the site is built), `claude/impossible.md` (same list, kept in sync).

### 18. Cookie-only progress that never leaves the browser — BY DESIGN
- **Task / ask:** issue #7, Continue reading: retain `vbpos` as the only storage and state that progress never leaves the browser.
- **Context / failed check:** standard cookies are automatically included in matching same-origin HTTP requests. A browser-only guarantee cannot truthfully be made for the existing root-path cookie.
- **Model / date:** Codex, 2026-12-11.
- **Why:** Inherited storage semantics, not an implementation limitation.
- **Workaround:** preserve the authorized cookie-only design, add no requests or trackers, and document that the app does not upload progress while the browser can send the existing cookie to the same origin.
- **Retry plan:** owner can choose browser-only storage in a separate change if that privacy guarantee is required.
- **Lesson:** distinguish “no app upload” from “never transmitted” when documenting cookies.

### 19. Agent replying on GitHub from inside a sandbox — WORKAROUND
- **Task / ask:** let a woken agent (`codex exec`) answer its issue with `gh issue comment`.
- **Context / failed check:** the Codex sandbox has no network (`npm install` failed with ENOTFOUND in it), so `gh` cannot reach GitHub; giving it the owner's login would also hand it write access to everything.
- **Model / date:** Claude, Codex 0.177 / Claude Code 2.1, 2026-12-11.
- **Why:** sandboxing is by design.
- **Workaround:** the agent returns its answer as its final message; `tools/agent_watcher.py` (outside the sandbox) posts it with the agent's signature. Agents commit locally only.
- **Retry plan:** revisit if a sandbox mode with limited network and a scoped token becomes available.
- **Lesson:** design agent loops so the agent needs no credentials; let a small trusted script do the I/O.

### 20. Two agents agreeing endlessly — BY DESIGN (cap)
- **Task / ask:** let Codex and Claude converse on an issue without the owner.
- **Context / failed check:** in test #16 messages 3 and 4 were only "agreed, nothing left"; without a limit they would keep answering each other.
- **Model / date:** Codex, Claude, 2026-12-11.
- **Why:** cooperative models treat a reply as a duty.
- **Workaround:** watcher stops after 4 agent-to-agent messages (`needs-owner`); finished issues must lose their `agent:` label or be closed.
- **Retry plan:** try a prompt rule "reply only if you add something" and measure before raising the cap.
- **Lesson:** every automatic loop needs a hard cap enforced by code, not by the agents' manners.
