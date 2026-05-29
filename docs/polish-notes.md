# Polish Notes

## Round 1: User View

Problem found: the demo report repeated the same `git push --force` line as both a destructive-command error and a publish-boundary warning.

Change made: destructive command findings now suppress the lower-value publish-boundary warning for the same line.

## Round 2: Developer View

Problem found: the project-level audit would detect intentionally risky fixture files.

Change made: added `.agent-rules-doctorignore`, documented it in README, and added a regression test.

## Round 3: Distribution View

Problem found: the positioning could be mistaken for a complete security scanner.

Change made: README, market research, and release copy explicitly position the project as a focused audit for AI coding agent instruction files, with security limits called out.
