**[Codex]** implements issue #7, owner decision: Codex position #3.

## What and why

Returning readers get a homepage “Continue reading” button naming their saved book and chapter in the current reader language. One tap uses the existing `data-go` / `openRead()` flow. Visitors without a valid saved position see no new UI. The startup reader render no longer saves a default position; actual chapter navigation continues to save it.

`loadPos()` rejects malformed, out-of-range, wrong-type and structurally invalid cookie values before restoring a position. Language changes refresh the label after translated UI data loads. Book names use `bn()` and chapter labels use `LX().chap`, exactly as the reader heading does.

## Storage and privacy

The existing `vbpos` cookie stores book and chapter only: the last book index (`b`) and a map of book indices to last chapter numbers (`c`). It retains the existing one-year expiry, root path and SameSite=Lax setting. No trackers, additional cookies, storage APIs or network requests were added.

Cookies are sent to the site's own server with ordinary matching requests, including page and data requests. The app adds no separate upload or third-party transmission of reading progress. We do not claim that this cookie data never leaves the browser.

## How I checked

- **PASS:** `python3 -I tools/build_lang_pages.py` regenerates all 15 language pages; none were hand-edited.
- **PASS (16 languages):** `python3 -I tools/smoke_test.py http://localhost:8000 --browser` covers all 16 languages and equal JSON UI key sets, plus new saved-position/mobile regression checks.
- **PASS (41 cases):** Focused Chromium checks at 390×844: en, he, ja, ar; no cookie including reload, valid 1 Samuel 17 cookie including tap and reload, malformed JSON/encoding, null, invalid book/chapter, arrays, numeric strings and prototype-shaped data; no page errors or homepage horizontal overflow.
- Fresh visit → choose 1 Samuel 17 in the reader → reload homepage → shortcut appears.
- Before/after captures use latest main and the working branch with the same saved cookie at 390×844. Viewed English and Hebrew screenshots; Japanese capture also included.

| Language | Before | After |
|---|---|---|
| en | ![English before](screenshots/continue-reading/en-before.png) | ![English after](screenshots/continue-reading/en-after.png) |
| he (RTL) | ![Hebrew before](screenshots/continue-reading/he-before.png) | ![Hebrew after](screenshots/continue-reading/he-after.png) |

## Risks and review

All 16 new labels, including en, zh and zht, are listed individually as **model-translated, needs native review** in [the translation inventory](continue-reading-translations.md). Existing cookie data has no authenticity mechanism: valid in-range edits remain indistinguishable from genuine saved positions; invalid data is safely hidden.

Reviewer from a different agent: run the checks and report results. Only the owner merges.
