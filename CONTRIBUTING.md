# Contributing to MarketPulse

## 1. Mandatory cycle: Issue -> branch -> PR -> review -> merge

1. **Issue**: goal, acceptance criteria, planned files, dependencies, developer, reviewer,
   verifiable result ("Feature / task" template).
2. **Branch** from an up-to-date `main`:
   ```bash
   git switch main && git pull
   git switch -c feature/issue-12-dash-dashboard
   ```
3. **Commits**: small and meaningful, in Conventional Commits format:
   `feat:`, `fix:`, `test:`, `docs:`, `ci:`, `chore:`, `refactor:`.
4. **Local checks** before every push: `./scripts/check.sh` (ruff + pytest, same as the CI).
5. **Pull Request** to `main`: description, `Closes #<issue>`, test instructions, limitations.
6. **Review** by someone other than the author: read "Files changed", run the code, post a precise
   technical comment; use "Request changes" only for a real problem.
7. **Merge** (Squash and merge) only once the review is approved and `lint` and `test` are green.
   Then everyone syncs: `git switch main && git pull`.

## 2. Naming

| Item | Convention | Example |
|---|---|---|
| Branch | `<type>/issue-<n>-<topic>` | `feature/issue-8-align-series` |
| PR title | Conventional Commits | `feat(analytics): align three series on common dates` |
| Commit | Conventional Commits | `test(analytics): cover missing dates` |

The PR title becomes the commit message on `main` (squash): it drives the version number.
`feat:` gives a MINOR version, `fix:` a PATCH version; `docs:`, `test:`, `ci:` and `chore:` do not
create a version.

## 3. Conflicts

A conflict appears when two branches change the same lines. Git inserts the markers
`<<<<<<<`, `=======` and `>>>>>>>`. Resolve it on your own branch: `git switch my-branch`,
`git merge main`, edit the file to keep the right code, remove the markers, then run
`./scripts/check.sh`, `git add`, `git commit`, `git push`. Never create an artificial conflict
on the project repository.

## 4. Security

Never commit passwords, tokens, SSH keys, `.env` files or Bloomberg credentials.
The project does not need any secret.
