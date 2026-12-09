# Changelog

All notable changes to `django-themekit` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.2]

- Add Django 6.1 support with CI coverage on Python 3.12 through 3.14.

## [0.1.1] - 2026-08-13

### Added

* Public `themekit.testing` API for testing themed template resolution in consuming Django projects.
* `use_theme()` context manager for temporarily forcing a theme or ordered theme fallback chain during tests.
* Support for `use_theme(None)` to explicitly disable theming within a test context.
* `assert_template_used()` helper for asserting that a specific physical Django template participated in rendering.
* `assert_themed_template_used()` helper for asserting that ThemeKit rendered a themed variant of a canonical template.
* Support for nested `use_theme()` contexts with correct restoration of the preceding test theme.
* Tests verifying that forced test themes override normal configured and session-based theme selection.

### Changed

* ThemeKit request-local state now distinguishes between an unset theme state and an explicitly empty theme chain.
* An unset request-local state continues to fall back to `THEMEKIT_THEME`.
* An explicitly empty request-local state now suppresses configured-theme fallback, allowing selectors and tests to intentionally render without a theme.
* ThemeKit's testing assertions reuse the package's real template-candidate resolution logic rather than duplicating themed path conventions.

### Fixed

* Custom selectors returning an empty theme value can now intentionally disable theming for a request instead of unexpectedly falling back to `THEMEKIT_THEME`.
* Nested testing contexts now correctly restore an outer theme after an inner explicitly unthemed context exits.

## [0.1.0] - 2026-08-03

### Added

* Initial public release of `django-themekit`.
* Theme-aware Django template resolution with transparent fallback to canonical templates.
* Support for a single configured theme through `THEMEKIT_THEME`.
* Support for ordered theme fallback chains through `THEMEKIT_THEME`.
* Sibling themed template overrides such as:

  * `pages/themes/phoenix/home.html`
* Global themed template overrides such as:

  * `themes/phoenix/pages/home.html`
  * `themes/phoenix/base.html`
* Transparent fallback to the originally requested template when no themed override exists.
* Support for themed root templates such as `base.html`.
* Theme-aware Django template inheritance without requiring changes to existing `{% extends %}` declarations.
* Generic `ThemedLoader` capable of wrapping Django filesystem, app-directory, cached, and compatible custom template loaders.
* Support for conventional installed-app `templates/` directories as well as project-defined `TEMPLATES["DIRS"]`.
* Request-local theme state backed by `ContextVar`.
* Built-in request theme selection using the following priority:

  1. Session theme.
  2. User theme attribute.
  3. Configured `THEMEKIT_THEME`.
* Pluggable request theme selectors through `THEMEKIT_SELECTOR`.
* Configurable session theme key through `THEMEKIT_SESSION_KEY`.
* Configurable user theme attribute through `THEMEKIT_USER_ATTRIBUTE`.
* `ThemeMiddleware` for request-specific theme selection and activation.
* `ThemedHttpRequest` typing for ThemeKit request attributes.
* Template context processor exposing:

  * `theme`
  * `theme_chain`
* Optional ThemeKit debug response headers through `THEMEKIT_DEBUG_HEADER`.
* Optional disabling of themed Django error templates through `THEMEKIT_DISABLE_ERROR_TEMPLATES`.
* Django system checks for common ThemeKit configuration problems.
* Explicit handling of already-themed template paths to prevent recursive theme rewriting.
* Public helpers for inspecting current and active theme state:

  * `get_current_theme()`
  * `get_current_theme_chain()`
  * `get_active_theme()`
  * `get_active_theme_chain()`
* Full typing support with a `py.typed` marker.
* Support for Python 3.11 through 3.14.
* Support for Django 5.2 and Django 6.0.
* Unit and end-to-end Django integration tests.
* 100% statement and branch test coverage.

### Design

* ThemeKit is intentionally a template-resolution engine rather than a theme-building framework.
* Existing Django templates remain valid and continue rendering normally when no matching themed override exists.
* ThemeKit does not require themes to be complete; a theme may override one template, several templates, or an entire application.
* ThemeKit does not prescribe CSS frameworks, asset pipelines, frontend tooling, database models, theme manifests, or how visual themes are authored.
* Theme selection is separated from template resolution so applications can implement tenant, organization, hostname, preview, experiment, or other project-specific policies without modifying ThemeKit.

[Unreleased]: https://github.com/fifoa-labs/django-themekit/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/fifoa-labs/django-themekit/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/fifoa-labs/django-themekit/releases/tag/v0.1.0
