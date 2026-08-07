<!-- .claude/commands/commit.md -->
Help the user commit following this repo's git conventions. Do NOT run `git add`, `git commit`, or any other state-changing git command yourself — this command only prepares information for the user, who runs the actual commands themselves.

1. Run read-only checks: `git status` and `git diff` (staged and unstaged) to see what changed.
2. Check nothing sensitive would be committed (secrets, .env files, credentials) even if the filename looks innocuous — inspect contents, not just names. Flag anything suspicious instead of silently proceeding.
3. Work out which files belong in this commit. If unrelated changes are mixed together, say so and suggest splitting into separate commits rather than lumping them into one `git add`.
4. Pick a type prefix based on the change, matching this repo's history (`git log --oneline`):
   - `feat` — new functionality or experiment
   - `fix` — bug fix
   - `chore` — tooling, config, deps, housekeeping
   - `docs` — documentation only
   - `refactor` — code change with no behavior change
   - `test` — adding or fixing tests
5. Write the commit message as `type : short, imperative description` (e.g. `feat : add audit command`). Keep the summary line under ~70 characters. Add a body only if the change needs explaining beyond the diff.
6. Output the exact commands the user should run themselves, e.g.:
   ```
   git add <files>
   git commit -m "type : description"
   ```
   Stop there — never execute these commands, and never push.
