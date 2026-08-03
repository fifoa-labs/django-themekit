"""
tests/test_context_processors.py

Tests for ThemeKit's template context processor.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.test import RequestFactory, override_settings

from themekit.context_processors import theme
from themekit.state import clear_current_theme, set_current_theme

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def clear_theme_state() -> Iterator[None]:
    """Prevent active theme state from leaking between tests."""
    clear_current_theme()

    try:
        yield
    finally:
        clear_current_theme()


def test_context_processor_exposes_empty_theme_state() -> None:
    """Templates should receive empty values when no theme is active."""
    request = RequestFactory().get("/")

    assert theme(request) == {
        "theme": None,
        "theme_chain": (),
    }


@override_settings(THEMEKIT_THEME="phoenix")
def test_context_processor_exposes_configured_theme() -> None:
    """Templates should receive the configured theme."""
    request = RequestFactory().get("/")

    assert theme(request) == {
        "theme": "phoenix",
        "theme_chain": ("phoenix",),
    }


@override_settings(THEMEKIT_THEME="phoenix")
def test_context_processor_prefers_current_theme() -> None:
    """Request-local theme state should override configured themes."""
    request = RequestFactory().get("/")

    set_current_theme(["customer", "phoenix"])

    assert theme(request) == {
        "theme": "customer",
        "theme_chain": ("customer", "phoenix"),
    }


def test_context_processor_exposes_complete_theme_chain() -> None:
    """Templates should receive the complete fallback chain."""
    request = RequestFactory().get("/")

    set_current_theme(
        [
            "preview",
            "customer",
            "phoenix",
        ],
    )

    assert theme(request) == {
        "theme": "preview",
        "theme_chain": (
            "preview",
            "customer",
            "phoenix",
        ),
    }
