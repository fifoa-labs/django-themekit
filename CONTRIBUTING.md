# Contributing

Thank you for your interest in contributing to `django-themekit`.

Contributions are welcome, including bug fixes, documentation improvements, tests, compatibility updates, and focused enhancements that fit the scope of the project.

## Development Setup

Clone the repository:

```bash
git clone https://github.com/fifoa-labs/django-themekit.git
cd django-themekit
```

Install and synchronize the development environment:

```bash
make sync
```

The project uses `uv` for Python environment and dependency management.

## Development Requirements

`django-themekit` maintains strict quality checks for:

* formatting
* linting
* static typing
* Django system checks
* tests
* branch coverage
* package builds
* distribution metadata
* wheel contents
* clean-wheel installation

Before submitting a change, run:

```bash
make check
```

For full coverage validation:

```bash
make coverage
```

Before preparing a release or validating packaging changes:

```bash
make release-check
```

## Formatting and Linting

Format the project with:

```bash
make format
```

Verify formatting without modifying files:

```bash
make format-check
```

Run Ruff:

```bash
make lint
```

Run mypy:

```bash
make typecheck
```

## Tests

Run the complete test suite:

```bash
make test
```

Run tests in parallel:

```bash
make test-fast
```

Run the suite with branch coverage:

```bash
make coverage
```

The project targets 100% statement and branch coverage. New behavior should normally include tests covering both successful behavior and relevant fallback or failure paths.

## Test Organization

Tests generally mirror the source module they cover.

For example:

```text
src/themekit/conf.py
tests/test_conf.py

src/themekit/loaders.py
tests/test_loaders.py

src/themekit/testing/assertions.py
tests/testing/test_assertions.py
```

End-to-end behavior involving Django middleware, template loading, inheritance, and rendering belongs in the integration tests where appropriate.

## Django Compatibility

The supported Django and Python versions are defined in `pyproject.toml` and exercised by CI.

Changes should avoid relying unnecessarily on undocumented Django internals. ThemeKit should behave like a small extension of Django's template system rather than replacing it.

## Project Scope

ThemeKit is intentionally focused.

Its primary responsibility is:

> Given a Django template name and an active theme chain, determine which existing template Django should render.

ThemeKit does not aim to become a frontend framework or theme-management platform.

Features involving CSS frameworks, JavaScript tooling, static asset pipelines, theme marketplaces, database-backed theme management, or visual theme builders are generally outside the project's core scope.

Proposals should preserve ThemeKit's ability to remain small, composable, and transparent to existing Django applications.

## Backward Compatibility

Existing Django template behavior is an important part of ThemeKit's contract.

A project using:

```text
templates/pages/home.html
```

should continue to work normally when no matching themed override exists.

Changes to template resolution order, fallback behavior, selector semantics, or public APIs should therefore be treated carefully and accompanied by regression tests.

## Public APIs

Public APIs should be deliberate and kept small.

Runtime APIs are exposed through:

```python
from themekit import ...
```

Testing utilities are exposed separately through:

```python
from themekit.testing import ...
```

Internal implementation details should not be promoted to the package root unless they are intended to become supported long-term interfaces.

## Pull Requests

Keep pull requests focused on one logical change whenever practical.

A good pull request should:

* explain the problem being solved
* describe the chosen approach
* include tests for new or changed behavior
* update documentation when public behavior changes
* preserve supported Python and Django compatibility
* pass the complete project validation suite

Before opening a pull request, please run:

```bash
make check
```

For changes affecting packaging or releases, also run:

```bash
make release-check
```

## Bug Reports

When reporting a bug, please include enough information to reproduce it, including when relevant:

* `django-themekit` version
* Django version
* Python version
* relevant `TEMPLATES` configuration
* relevant `THEMEKIT_*` settings
* requested template name
* active theme or theme chain
* expected template
* template actually rendered
* minimal traceback or error message

A minimal reproducible example is especially helpful for template-resolution issues.

## Feature Requests

Feature requests are welcome.

Please describe the use case as well as the proposed feature. In particular, explain why the behavior belongs in ThemeKit rather than in application-specific theme selection, frontend tooling, or another package.

Keeping the core engine focused is a project priority.

## License

By contributing to this project, you agree that your contributions will be licensed under the project's MIT License.
