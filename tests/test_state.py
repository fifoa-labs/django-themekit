"""
tests/test_state.py

Tests for ThemeKit's request-local theme state.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.test import override_settings

from themekit.state import (
    clear_current_theme,
    get_active_theme,
    get_active_theme_chain,
    get_current_theme,
    get_current_theme_chain,
    reset_current_theme,
    set_current_theme,
)

if TYPE_CHECKING:
    from collections.abc import Iterator


@pytest.fixture(autouse=True)
def clear_theme_state() -> Iterator[None]:
    """Prevent theme state from leaking between tests."""
    clear_current_theme()

    try:
        yield
    finally:
        clear_current_theme()


def test_current_theme_state_is_empty_initially() -> None:
    """Theme state should default to an empty chain."""
    assert get_current_theme_chain() == ()
    assert get_current_theme() is None


def test_set_current_theme_accepts_string() -> None:
    """A theme string should become the active one-item chain."""
    set_current_theme("phoenix")

    assert get_current_theme_chain() == ("phoenix",)
    assert get_current_theme() == "phoenix"


def test_set_current_theme_accepts_sequence() -> None:
    """A sequence should preserve its theme fallback order."""
    set_current_theme(["customer", "phoenix"])

    assert get_current_theme_chain() == ("customer", "phoenix")
    assert get_current_theme() == "customer"


def test_set_current_theme_normalizes_value() -> None:
    """Stored theme state should use the shared normalization rules."""
    set_current_theme([" customer ", "", "phoenix", "customer"])

    assert get_current_theme_chain() == ("customer", "phoenix")


def test_set_current_theme_with_none_clears_state() -> None:
    """Setting no theme should clear the active chain."""
    set_current_theme("phoenix")
    set_current_theme(None)

    assert get_current_theme_chain() == ()
    assert get_current_theme() is None


def test_clear_current_theme_resets_state() -> None:
    """Explicit clearing should remove the active theme chain."""
    set_current_theme("phoenix")
    clear_current_theme()

    assert get_current_theme_chain() == ()
    assert get_current_theme() is None


def test_reset_current_theme_restores_previous_state() -> None:
    """A context token should restore the state it replaced."""
    set_current_theme("phoenix")
    token = set_current_theme("preview")

    assert get_current_theme_chain() == ("preview",)

    reset_current_theme(token)

    assert get_current_theme_chain() == ("phoenix",)


def test_nested_theme_state_restores_in_order() -> None:
    """Nested changes should unwind to each preceding theme chain."""
    original_token = set_current_theme("phoenix")
    preview_token = set_current_theme(["preview", "phoenix"])

    assert get_current_theme_chain() == ("preview", "phoenix")

    reset_current_theme(preview_token)

    assert get_current_theme_chain() == ("phoenix",)

    reset_current_theme(original_token)

    assert get_current_theme_chain() == ()


@override_settings(THEMEKIT_THEME="phoenix")
def test_active_theme_chain_uses_configuration_without_current_state() -> None:
    """Configured themes should apply when no request-local state exists."""
    assert get_active_theme_chain() == ("phoenix",)
    assert get_active_theme() == "phoenix"


@override_settings(THEMEKIT_THEME="phoenix")
def test_active_theme_chain_prefers_current_state() -> None:
    """Request-local state should override configured themes."""
    set_current_theme(["customer", "phoenix"])

    assert get_active_theme_chain() == ("customer", "phoenix")
    assert get_active_theme() == "customer"


def test_active_theme_is_none_without_any_theme() -> None:
    """No current or configured theme should produce no active theme."""
    assert get_active_theme_chain() == ()
    assert get_active_theme() is None


@override_settings(THEMEKIT_THEME="phoenix")
def test_explicit_empty_current_theme_suppresses_configuration() -> None:
    """An explicit empty request theme should disable configured theming."""
    set_current_theme(None)

    assert get_current_theme_chain() == ()
    assert get_active_theme_chain() == ()
    assert get_active_theme() is None


@override_settings(THEMEKIT_THEME="phoenix")
def test_clear_current_theme_restores_configured_fallback() -> None:
    """Clearing request state should restore configured theme fallback."""
    set_current_theme(None)

    assert get_active_theme_chain() == ()

    clear_current_theme()

    assert get_active_theme_chain() == ("phoenix",)
    assert get_active_theme() == "phoenix"
