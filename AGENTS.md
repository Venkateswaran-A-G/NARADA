# NARADA — standing rules for AI agents

- Working directory is D:\NARADA. Run every terminal command from here.
- Python is always: .\.venv\Scripts\python.exe -m ...
- Never read, print or modify .env. Never modify .venv. Never install packages.
- Never run git commit, git push, git checkout or git reset. The human commits in GitHub Desktop.
- Do not create planning, design, summary or walkthrough documents. The only documentation file an
  agent may touch is docs/AUDIT_LOG.md.
- Tests are unittest only: no pytest, no fixtures, no bare assert.
- Never claim a test passed without the test count and status line. "Ran 0 tests" is a failure.
- Keep existing test counts unless the task changes them explicitly. If a count drops, stop and report.
- Record every change in docs/AUDIT_LOG.md with exact commands and real output.