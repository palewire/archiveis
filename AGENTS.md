# Agent Guide

archiveis is a small Python library and command-line tool that wraps the
archive.is capturing service. Its public API (`archiveis.capture` and the
`archiveis` command) is released on PyPI, so do not change its behavior
without a clear request.

## Repository Structure

- `archiveis/`: The package (`api.py` holds the functions and the Click command).
- `tests/`: Tests. `test_capture.py` has a live test that call archive.is.
- `scripts/`: Development helpers for worktrees and the suppression check.
- `pyproject.toml`: Package metadata and all tool settings.
- `.github/workflows/`: Tests, CodeQL, Scorecard, and release workflows.
- `Makefile`: Common development and verification commands.

## Project Setup

Dependencies are locked in `uv.lock`. Runtime dependencies (`requests`, `click`)
go in `[project].dependencies`. Development and test tools go
in `[dependency-groups]`. The package supports Python 3.11 to 3.14.

The version comes from git tags through `setuptools_scm`. Never edit a version
number by hand, and never create tags or releases without human approval.

### Tests that need archive.is

`test_capture_live` calls archive.is for real, so it is marked `live` and left out
of `make test` and routine CI. Run it on demand with `make test-live` or the
"Live tests" workflow (manual trigger). It needs no keys. The other tests use
mocks.

## Development Workflow

Install dependencies with:

```sh
make bootstrap
```

The bootstrap uses Git metadata to identify the primary checkout. In a linked
worktree, it can share the primary checkout's ignored `.env` and creates an
ignored `.env.worktree` with a stable `WORKTREE_ID`. Applications must
explicitly load dotenv files; when they do, `.env.worktree` should load after
`.env`.

Use these commands while making changes:

```sh
make check   # Fast, non-mutating lint, format, and type checks
make verify  # Full local CI suite: checks, tests, build, and package import
```

Use `make fix` or `make format` only when changes to source files are
intended. `make hooks` may also modify files.

### Lint and type suppressions

`make check` includes `make suppression-check`. It lists every `# noqa`,
`# ty: ignore[...]` and `# type: ignore` comment in the Python files and
compares the list with `scripts/suppression_baseline.json`. It fails when a
suppression is new, or when the baseline lists one that is gone. It never
writes the baseline.

Never add a suppression just to make a check pass. Fix the code first. If a
suppression is truly needed, name the rule and write the reason after it, for
example `# noqa: S603 - fixed argument list`.

To remove entries after cleaning up, run
`uv run python scripts/check_suppression_inventory.py --write-baseline`.
To approve a new suppression, first get a reviewer to agree. Then run
`uv run python scripts/check_suppression_inventory.py --write-baseline --allow-growth`
and commit the baseline in the same pull request, so the diff shows the new
entry.

### Agent skills

Skills are short instruction files that an assistant loads for a particular
job. They live in `.github/skills/<name>/SKILL.md`, and this template ships
two examples: `code-review` and `work-safely`. Run `make link-skills` (also part
of `make bootstrap`) to link `.claude/skills` to that folder so Claude Code
finds them. It is safe to re-run, and it refuses to replace a real
`.claude/skills` folder.

To add a skill, create `.github/skills/<name>/SKILL.md` that starts with a
front matter block holding `name` (the same as the folder name) and
`description` (what it does and when to use it), then plain-language steps.
`tests/test_skills.py` checks this layout, and the Validate agent skills
workflow runs `gh skill publish .github/skills --dry-run`, which publishes
nothing.

## Worktrees and Parallel Agents

Start new work from the remote copy of `master`. Fetch first, then branch from
`origin/master`, then set up the new worktree:

```sh
git fetch origin master
git worktree add -b my-branch ../my-repo-my-branch origin/main
cd ../my-repo-my-branch
make bootstrap
```

Never branch from local `master`. It goes stale quickly in any repository where
bots or several people merge all day, and a branch cut from it carries old code.

- Edit only the current checkout. Never modify the primary checkout or sibling
  worktrees.
- Avoid broad clean, reset, or delete operations. Do not stop services that may
  be shared with another checkout or agent.
- Do not run `git stash`, `git reset`, `git clean`, or `git checkout -- .` in a
  checkout that another session may be using. The stash list is shared by every
  worktree of a repository, so one agent stashing and popping can briefly
  remove everyone else's uncommitted edits. To set work aside, make a temporary
  WIP commit on your own branch.
- Edit files with the editor tools, not `sed -i`. On macOS, `sed -i` leaves
  backup files such as `file.py-E`. They show up as stray untracked files and
  can break packaging tests. For find-and-replace in a shell, use a tool such
  as `sd`, or a short Python script.
- Give each agent its own worktree.
- When you split work between agents, give each one a list of files it may
  change. Tell it to leave everything else alone, and to stop and report, not
  fix, anything outside its list.
- Agents that share one checkout must not commit. The coordinating session
  runs the checks and makes the commits. Agents that each have their own
  worktree commit on their own branch but do not push. The coordinating session
  brings the branches together (rebase them one on another, or cherry-pick),
  runs `make check` and the full tests on the combined result, and only then
  pushes.
- Coordinate ownership of conflict-prone files such as lockfiles, schemas,
  migrations, snapshots, and generated artifacts.
- Serialize or stack changes that update state which cannot be merged safely.
- Never hand-edit files declared as generated; use their generator.
- `pytest-xdist` runs tests in parallel, but it does not isolate external
  resources across worktrees. Give each worktree separate ports, databases,
  caches, containers, and similar resources when tests use them.

### Finish and clean up

After a pull request merges, remove its worktree and local branch.
`make prune-worktrees` lists what is safe to remove; add `ARGS=--apply` to
remove those, one question at a time. Keep only a handful of worktrees open at
once (about five), because each is a full copy with its own installed packages.
Never delete a worktree that has uncommitted or unpushed work.

After adding a library package, verify its wheel can be installed and imported:

```sh
make package-check
```

## Releases

A tag push runs the Testing and distribution workflow, which publishes to PyPI
with the `PYPI_API_TOKEN` repository secret. Agents may prepare and validate a
release but must not create tags, releases, or
package publications without explicit human approval.

## Change Guidelines

- Keep production code, tests, package configuration, and documentation aligned.
- Add tests for new library behavior under `tests/`. Mock archive.is in new tests.
- Write Google-style docstrings for every function, including private ones.
  Ruff checks the style and requires `Returns` and `Raises` sections when the
  code returns or raises. Also list every argument under `Args` and add an
  `Examples` section. Ruff cannot require `Examples`, but pytest runs them as
  doctests, so write them to pass (mark ones that cannot run with
  `# doctest: +SKIP`).
- Use the configured Ruff and ty checks; do not introduce duplicate tooling
  without a project need.
- Never commit generated build output, virtual environments, `.env` files,
  `.env.worktree`, or credentials.
