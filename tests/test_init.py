"""
tests/test_init.py

Tests for django-themekit's public package API.
"""

from __future__ import annotations

import themekit
from themekit.middleware import ThemedHttpRequest, ThemeMiddleware
from themekit.state import (
    get_active_theme,
    get_active_theme_chain,
    get_current_theme,
    get_current_theme_chain,
)


def test_public_api_exports_expected_objects() -> None:
    """The package root should expose ThemeKit's supported public API."""
    assert themekit.ThemeMiddleware is ThemeMiddleware
    assert themekit.ThemedHttpRequest is ThemedHttpRequest
    assert themekit.get_current_theme is get_current_theme
    assert themekit.get_current_theme_chain is get_current_theme_chain
    assert themekit.get_active_theme is get_active_theme
    assert themekit.get_active_theme_chain is get_active_theme_chain


def test_public_api_is_explicit() -> None:
    """The package should declare its supported public exports."""
    assert themekit.__all__ == [
        "ThemeMiddleware",
        "ThemedHttpRequest",
        "get_active_theme",
        "get_active_theme_chain",
        "get_current_theme",
        "get_current_theme_chain",
    ]
