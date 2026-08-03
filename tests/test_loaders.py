"""
tests/test_loaders.py

Tests for ThemeKit's Django template loader.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from django.template import TemplateDoesNotExist
from django.template.loader import get_template
from django.test import override_settings

from themekit.state import clear_current_theme, set_current_theme

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


@pytest.fixture(autouse=True)
def clear_theme_state() -> Iterator[None]:
    """Prevent active theme state from leaking between tests."""
    clear_current_theme()

    try:
        yield
    finally:
        clear_current_theme()


def write_template(path: Path, content: str) -> None:
    """Write a template, creating its parent directories as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def render_template(template_name: str) -> str:
    """Load and render a template without additional context."""
    template = get_template(template_name)
    return template.render({}).strip()


def template_settings(
    template_directory: Path,
) -> list[dict[str, Any]]:
    """Build isolated template settings using ThemeKit's loader."""
    return [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "DIRS": [str(template_directory)],
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": [
                    (
                        "themekit.loaders.ThemedLoader",
                        [
                            "django.template.loaders.filesystem.Loader",
                        ],
                    ),
                ],
            },
        },
    ]


def test_loader_prefers_sibling_themed_override(
    tmp_path: Path,
) -> None:
    """A sibling themed template should override the original."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "pages/themes/phoenix/home.html",
        "phoenix",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "phoenix"


def test_loader_supports_nested_sibling_overrides(
    tmp_path: Path,
) -> None:
    """Sibling resolution should work at arbitrary directory depth."""
    templates = tmp_path / "templates"

    write_template(
        templates / "accounts/profile/detail.html",
        "ordinary",
    )
    write_template(
        templates / "accounts/profile/themes/phoenix/detail.html",
        "phoenix",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("accounts/profile/detail.html") == "phoenix"


def test_loader_prefers_leftmost_theme(
    tmp_path: Path,
) -> None:
    """The first matching theme in the chain should win."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "pages/themes/phoenix/home.html",
        "phoenix",
    )
    write_template(
        templates / "pages/themes/customer/home.html",
        "customer",
    )

    set_current_theme(["customer", "phoenix"])

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "customer"


def test_loader_uses_next_theme_when_first_is_missing(
    tmp_path: Path,
) -> None:
    """A missing higher-priority override should try the next theme."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "pages/themes/phoenix/home.html",
        "phoenix",
    )

    set_current_theme(["customer", "phoenix"])

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "phoenix"


def test_loader_uses_global_override(
    tmp_path: Path,
) -> None:
    """A global theme tree should be able to override a template."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "themes/phoenix/pages/home.html",
        "phoenix",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "phoenix"


def test_sibling_override_precedes_global_override(
    tmp_path: Path,
) -> None:
    """Sibling overrides should take priority over global overrides."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "pages/themes/phoenix/home.html",
        "sibling",
    )
    write_template(
        templates / "themes/phoenix/pages/home.html",
        "global",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "sibling"


def test_loader_themes_root_base_template(
    tmp_path: Path,
) -> None:
    """A global theme should override a root-level base template."""
    templates = tmp_path / "templates"

    write_template(
        templates / "base.html",
        "ordinary base",
    )
    write_template(
        templates / "themes/phoenix/base.html",
        "phoenix base",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("base.html") == "phoenix base"


def test_loader_falls_back_to_original_template(
    tmp_path: Path,
) -> None:
    """Missing themed overrides should preserve normal rendering."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "ordinary"


def test_renamed_override_does_not_affect_original(
    tmp_path: Path,
) -> None:
    """An unrelated themed filename should not override the request."""
    templates = tmp_path / "templates"

    write_template(
        templates / "pages/home.html",
        "ordinary",
    )
    write_template(
        templates / "pages/themes/phoenix/home2.html",
        "unrelated",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("pages/home.html") == "ordinary"


@override_settings(THEMEKIT_THEME="phoenix")
def test_loader_uses_configured_theme_without_middleware(
    tmp_path: Path,
) -> None:
    """THEMEKIT_THEME should work without request middleware."""
    templates = tmp_path / "templates"

    write_template(
        templates / "base.html",
        "ordinary",
    )
    write_template(
        templates / "themes/phoenix/base.html",
        "phoenix",
    )

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("base.html") == "phoenix"


@override_settings(THEMEKIT_THEME="phoenix")
def test_request_theme_precedes_configured_theme(
    tmp_path: Path,
) -> None:
    """Request-local theme state should override configuration."""
    templates = tmp_path / "templates"

    write_template(
        templates / "themes/phoenix/base.html",
        "phoenix",
    )
    write_template(
        templates / "themes/customer/base.html",
        "customer",
    )

    set_current_theme("customer")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("base.html") == "customer"


def test_loader_is_transparent_without_theme(
    tmp_path: Path,
) -> None:
    """No active or configured theme should use normal resolution."""
    templates = tmp_path / "templates"

    write_template(
        templates / "base.html",
        "ordinary",
    )

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("base.html") == "ordinary"


def test_error_template_theming_is_allowed_by_default(
    tmp_path: Path,
) -> None:
    """Standard error templates should be themeable by default."""
    templates = tmp_path / "templates"

    write_template(
        templates / "404.html",
        "ordinary 404",
    )
    write_template(
        templates / "themes/phoenix/404.html",
        "phoenix 404",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("404.html") == "phoenix 404"


@override_settings(THEMEKIT_DISABLE_ERROR_TEMPLATES=True)
def test_error_template_theming_can_be_disabled(
    tmp_path: Path,
) -> None:
    """Projects should be able to force ordinary error templates."""
    templates = tmp_path / "templates"

    write_template(
        templates / "404.html",
        "ordinary 404",
    )
    write_template(
        templates / "themes/phoenix/404.html",
        "phoenix 404",
    )

    set_current_theme("phoenix")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("404.html") == "ordinary 404"


def test_explicit_themed_path_loads_directly(
    tmp_path: Path,
) -> None:
    """Explicit themed names should not be rewritten recursively."""
    templates = tmp_path / "templates"

    write_template(
        templates / "themes/phoenix/base.html",
        "phoenix",
    )

    set_current_theme("customer")

    with override_settings(TEMPLATES=template_settings(templates)):
        assert render_template("themes/phoenix/base.html") == "phoenix"


def test_missing_template_still_raises(
    tmp_path: Path,
) -> None:
    """Missing ordinary and themed candidates should raise normally."""
    templates = tmp_path / "templates"
    templates.mkdir()

    set_current_theme("phoenix")

    with (
        override_settings(TEMPLATES=template_settings(templates)),
        pytest.raises(TemplateDoesNotExist),
    ):
        get_template("missing.html")
