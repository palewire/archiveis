---
applyTo: "tests/**/*.py"
---

# Python tests

- Run tests with `make test`, or `make test-serial` when debugging.
- Mock outside services such as web APIs, cloud storage, browsers, and email.
  Tests must never publish or send anything real.
- Mark each test with one of the markers declared in `pyproject.toml`: `unit`,
  `component`, `integration`, or `e2e`. Strict markers are on, so an unknown
  marker fails.
- Cover empty, missing, duplicated, and boundary input, not just the usual case.
- Keep strict markers and the 60 second timeout in `pyproject.toml`, and keep
  the coverage threshold (`COVERAGE_FAIL_UNDER` in the `Makefile`). Fix failing
  tests rather than weakening that configuration.
- Docstrings in tests are run as doctests. Write examples that pass, or leave
  them out.
