---
name: release
description: Cut an Agent Lab release — bump the version, update CHANGELOG.md, run every check, tag and push. Use only when the user asks to release or tag a version.
disable-model-invocation: true
---
# Release

1. Confirm the target version with the user (semantic versioning: content or features → minor, fixes → patch).
2. Update `version` in `pyproject.toml` and `agentprep/__init__.py`, and add a dated section to `CHANGELOG.md`
   (Added / Changed / Fixed, user-visible changes only).
3. Run `.\scripts\check.ps1`. Stop and report if anything fails.
4. Commit `Release vX.Y.Z`, then `git tag vX.Y.Z` and push the branch and the tag
   (`git push origin <branch> --tags`) — only after the user confirms.
5. Report: what changed, the CI link, and anything listed as "not verified".
