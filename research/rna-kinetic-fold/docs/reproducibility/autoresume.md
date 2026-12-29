# Automatic resumption

- Task: Windows Task Scheduler `rnakf-autoresume`, hourly, runs
  `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\autoresume.ps1`.
- The script launches `claude -p "<resume protocol>" --permission-mode bypassPermissions` in the project directory
  (same permission mode as the interactive sessions that built the project).
- Guards: `state/COMPLETE` → never resume; live lock `logs/autoresume.lock` → skip; files changed < 30 min → skip;
  another Claude Code process (VS Code extension or CLI) or a non-server project Python job running → skip
  (ISS-004). While a Claude Code panel is open in VS Code, auto-resume therefore does not start.
- Runs a read-only copy installed by `scripts/install_autoresume.ps1` at `<home>\rnakf_autoresume\`.
- Logs: `logs/autoresume.log` (decisions), `logs/autoresume_session.log` (session output).
- Disable: `schtasks /Change /TN rnakf-autoresume /DISABLE`; remove: `schtasks /Delete /TN rnakf-autoresume /F`.
- When the core project meets its acceptance criteria, the session writes the completion report and creates
  `state/COMPLETE`, which stops further automatic runs (the lncRNA phase requires explicit user authorisation).
