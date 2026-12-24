# Contributing

Clone the repository, move into the directory, and prepare the checkout.

```sh
make bootstrap
```

It works in the main checkout or a linked worktree, and installs the locked
dependencies with [uv](https://docs.astral.sh/uv/).

Install pre-commit to run quick automatic fixes against your work.

```sh
uv run pre-commit install
```

Run the fast, non-mutating checks (lint, format, types, dependencies, workflows).

```sh
make check
```

Run the full local suite before opening a pull request. It adds the tests and a
package build.

```sh
make verify
```

One test calls archive.is for real. It is marked `live` and is left out of
`make test`, `make verify` and routine CI, because the service is sometimes slow
or down. Run it on demand with `make test-live`, or start the "Live tests"
workflow from the Actions tab.

## Releasing

The version comes from git tags. A maintainer pushes a tag, and the Testing and
distribution workflow publishes to PyPI.
