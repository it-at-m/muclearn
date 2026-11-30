# Contributing

Thank you for contributing! To keep reviews efficient and minimize the number of review
cycles, please follow the quality gates and pre-merge checklist below.

## How to Contribute

Contributions are what make the open source community such an amazing place to learn,
inspire, and create. Any contributions you make are **greatly appreciated**.

If you have a suggestion that would make this better, please open an issue with the tag
"enhancement", fork the repo and create a pull request. You can also simply open an
issue with the tag "enhancement".
Don't forget to give the project a star! Thanks again!

1. Open an issue with the tag "enhancement"
2. Fork the Project
3. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
4. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
5. Push to the Branch (`git push origin feature/AmazingFeature`)
6. Open a Pull Request

More about expected behavior in the [CODE_OF_CONDUCT](./CODE_OF_CONDUCT.md) file.

## Setup

This project uses [uv](https://docs.astral.sh/uv/) for dependency management:

```bash
# Create the virtual environment and install all dependencies including dev tools
uv sync --dev

# Install the pre-commit hooks
uv run pre-commit install
```

## Quality gates (what we expect before opening a PR)

Before requesting review, ensure your changes satisfy the following gates locally and in
CI:

- Code lints cleanly (no new lint errors).
- Automatic lint fixes applied where possible.
- Code is formatted with ruff.
- Unit tests pass.
- New features come with tests.
- Follow repository code style and commit message conventions.

Running these checks locally reduces review iterations and speeds up merges.

## Required local commands

- Check linting:
  ```bash
  uv run ruff check .
  ```
- Auto-fix lintable issues:
  ```bash
  uv run ruff check --fix .
  ```
- Check formatting:
  ```bash
  uv run ruff format --check .
  ```
- Apply formatting:
  ```bash
  uv run ruff format .
  ```
- Run the tests:
  ```bash
  uv run pytest
  ```

## Pull request checklist

- [ ] All lint checks pass locally (use fix where possible).
- [ ] All tests pass locally.
- [ ] New features or bug fixes are covered by tests.
- [ ] Relevant documentation updated (README, CHANGELOG, docstrings).
- [ ] PR description explains the why (not just the what) and includes testing steps.

## CI expectations

CI will run the same quality gates. A PR that fails lint, tests or build will be blocked
from merging until fixed. Please treat CI failures as part of the normal feedback loop
and address them promptly.

## Releases

Releases are published to PyPI automatically by the
[publish workflow](./.github/workflows/publish.yml) whenever a version tag is
pushed. The workflow verifies that the tag matches the version in
`pyproject.toml`, runs lint and tests, builds the distributions and publishes
them via [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/)
(OIDC — no API token required).

To cut a release:

1. Bump the `version` field in `pyproject.toml`.
2. Update the [CHANGELOG](./CHANGELOG.md).
3. Commit and push to `main`.
4. Tag the release and push the tag:

   ```bash
   git tag 0.1.5        # a leading "v" (v0.1.5) also works
   git push origin 0.1.5
   ```

### One-time setup (already required before the first automated release)

1. On [PyPI](https://pypi.org), open the `muclearn` project → *Manage* →
   *Publishing* → add a *GitHub Trusted Publisher* with:
   - Owner: `it-at-m`
   - Repository: `muclearn`
   - Workflow name: `publish.yml`
   - Environment: `pypi`
2. On GitHub, open the repository → *Settings* → *Environments* → create an
   environment named `pypi`. Optionally protect it (e.g. required reviewers)
   so every release needs an approval.

Thank you for helping keep our codebase healthy and maintainable!
