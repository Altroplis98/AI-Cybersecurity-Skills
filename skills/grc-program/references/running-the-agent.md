# Running the Weekly Watch

Run this **on a company-managed device, with files in company-approved storage.** Two parts, and the first is enough on its own:

1. **The check (no AI).** `grc.py watch` reads the records and writes a digest. Nothing leaves the device.
2. **The agent (optional).** [`agents/grc-watch.md`](../../../agents/grc-watch.md) reads the digest and drafts next steps. It has read-only tools: it can't edit records, run commands, or send messages. What it reads does go to the AI service, so use it only with a **company-approved AI account**.

## Part 1: the check
Windows PowerShell:
```powershell
python .\skills\grc-program\scripts\grc.py watch "S:\Security\GRC\state.json" --out "S:\Security\GRC\digest.md"
```
Schedule it weekly with Task Scheduler (Windows) or cron (Linux, macOS), under an account that can read the records. If records contain errors, it stops and says why instead of writing a misleading digest.

## Part 2: the agent
Copy `grc-watch.md` into `.claude/agents/` in the folder that holds the records, then run this from that folder:
```powershell
claude -p --agent grc-watch "Review digest.md and state.json. Draft this week's next steps." | Out-File next-steps.md
```
Read the drafts before anyone acts on them. Test the command by hand before scheduling it, because options can change between Claude Code versions.
