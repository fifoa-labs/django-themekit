"""
tests/testing/test_assertions.py

Tests for ThemeKit's reusable template assertions.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from themekit.testing import (
    assert_template_used,
    assert_themed_template_used,
    use_theme,
)

if TYPE_CHECKING:
    from django.test import Client


def test_assert_template_used_accepts_rendered_template(
    client: Client,
) -> None:
    """The helper should accept a template that participated in rendering."""
    with use_theme(None):
        response = client.get("/")

    assert_template_used(
        response,
        "pages/home.html",
    )


def test_assert_template_used_rejects_unused_template(
    client: Client,
) -> None:
    """The helper should fail when the requested template was not rendered."""
    with use_theme(None):
        response = client.get("/")

    with pytest.raises(AssertionError):
        assert_template_used(
            response,
            "pages/themes/phoenix/home.html",
        )


def test_assert_themed_template_used_accepts_sibling_override(
    client: Client,
) -> None:
    """The helper should recognize sibling themed overrides."""
    with use_theme("phoenix"):
        response = client.get("/")

    assert_themed_template_used(
        response,
        template_name="pages/home.html",
        theme="phoenix",
    )


def test_assert_themed_template_used_accepts_global_override(
    client: Client,
) -> None:
    """The helper should recognize global themed overrides."""
    with use_theme("phoenix"):
        response = client.get("/inherited/")

    assert_themed_template_used(
        response,
        template_name="base.html",
        theme="phoenix",
    )


def test_assert_themed_template_used_rejects_missing_override(
    client: Client,
) -> None:
    """The helper should fail if no matching themed template rendered."""
    with use_theme(None):
        response = client.get("/")

    with pytest.raises(
        AssertionError,
        match="No themed template was rendered",
    ):
        assert_themed_template_used(
            response,
            template_name="pages/home.html",
            theme="phoenix",
        )


def test_assert_themed_template_used_requires_theme(
    client: Client,
) -> None:
    """The helper should require a usable theme name."""
    response = client.get("/")

    with pytest.raises(
        ValueError,
        match="theme must contain a non-empty theme name",
    ):
        assert_themed_template_used(
            response,
            template_name="pages/home.html",
            theme="",
        )


def test_assert_themed_template_used_requires_canonical_name(
    client: Client,
) -> None:
    """The helper should reject explicitly themed template names."""
    with use_theme("phoenix"):
        response = client.get("/")

    with pytest.raises(
        ValueError,
        match="canonical, unthemed template name",
    ):
        assert_themed_template_used(
            response,
            template_name="pages/themes/phoenix/home.html",
            theme="phoenix",
        )
