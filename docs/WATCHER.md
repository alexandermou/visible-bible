# Agent watcher (optional, runs on the owner's Mac)

Wakes Codex or Claude when an open issue labelled `agent:codex` / `agent:claude`
has a new message from the owner or the other agent. See `tools/agent_watcher.py`.

## Rules built in
- Only comments by the owner's login are trusted; everyone else is quoted as data.
- Max 4 agent-to-agent messages in a row, then label `needs-owner` and stop.
- `touch ~/.visible-bible-watcher/STOP` stops everything; delete the file to resume.
- One wake per message; 15-minute timeout; `--dry-run` wakes nothing.
- Agents commit only on local branches; the watcher posts their final message to the issue. The owner pushes and merges.

## Install (macOS)
1. Have a clone at `~/visible-bible`, and `gh auth status`, `codex --version`, `claude --version` all working.
2. Check the wake flags in `AGENTS` at the top of the script against `codex exec --help` and `claude --help`.
3. Try it: `python3 tools/agent_watcher.py --dry-run`
4. Save as `~/Library/LaunchAgents/org.visiblebible.watcher.plist` (replace YOU):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
 <key>Label</key><string>org.visiblebible.watcher</string>
 <key>ProgramArguments</key><array>
  <string>/usr/bin/python3</string>
  <string>/Users/YOU/visible-bible/tools/agent_watcher.py</string></array>
 <key>EnvironmentVariables</key><dict><key>PATH</key>
  <string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string></dict>
 <key>StartInterval</key><integer>180</integer>
 <key>RunAtLoad</key><true/>
</dict></plist>
```
5. `launchctl load ~/Library/LaunchAgents/org.visiblebible.watcher.plist`
   Stop: `launchctl unload` the same file. Log: `~/.visible-bible-watcher/watcher.log`.
