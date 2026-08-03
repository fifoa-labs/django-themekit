"""
tests/test_selectors.py

Tests for ThemeKit's request-aware theme selection.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from django.http import HttpRequest
from django.test import override_settings

from themekit.selectors import select_theme_chain


def make_request(
    *,
    session: Any = None,
    user: Any = None,
) -> HttpRequest:
    """Build a minimal request with optional session and user state."""
    request = HttpRequest()

    if session is not None:
        request.session = session

    if user is not None:
        request.user = user

    return request


def custom_selector(request: HttpRequest) -> str:
    """Return a fixed custom theme for selector tests."""
    del request
    return "tenant"


def custom_chain_selector(request: HttpRequest) -> list[str]:
    """Return a custom ordered fallback chain."""
    del request
    return ["tenant", "phoenix"]


def empty_selector(request: HttpRequest) -> None:
    """Intentionally disable themes for the request."""
    del request


class BrokenSession:
    """Session-like object whose lookup fails."""

    def get(self, key: str) -> object:
        """Raise while attempting to retrieve a session value."""
        raise RuntimeError(key)


@override_settings(THEMEKIT_THEME="phoenix")
def test_select_theme_chain_uses_configured_theme() -> None:
    """The configured theme should be used when no override exists."""
    request = make_request()

    assert select_theme_chain(request) == ("phoenix",)


def test_select_theme_chain_is_empty_without_any_theme() -> None:
    """Missing theme configuration should leave theming inactive."""
    request = make_request()

    assert select_theme_chain(request) == ()


@override_settings(THEMEKIT_THEME="phoenix")
def test_session_theme_has_highest_priority() -> None:
    """A session theme should override user and configured themes."""
    request = make_request(
        session={"theme": "preview"},
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("preview",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_user_theme_precedes_configured_theme() -> None:
    """A user theme should override the configured theme."""
    request = make_request(
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("customer",)


@override_settings(THEMEKIT_THEME=["site", "phoenix"])
def test_configured_theme_chain_preserves_order() -> None:
    """The configured fallback chain should retain its ordering."""
    request = make_request()

    assert select_theme_chain(request) == ("site", "phoenix")


@override_settings(THEMEKIT_THEME="phoenix")
def test_session_theme_chain_preserves_order() -> None:
    """A session may provide an ordered theme fallback chain."""
    request = make_request(
        session={"theme": ["preview", "phoenix"]},
    )

    assert select_theme_chain(request) == ("preview", "phoenix")


@override_settings(THEMEKIT_THEME="phoenix")
def test_empty_session_theme_falls_back_to_user() -> None:
    """An empty session value should not suppress the user theme."""
    request = make_request(
        session={"theme": "   "},
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("customer",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_empty_user_theme_falls_back_to_configuration() -> None:
    """An empty user value should not suppress configured themes."""
    request = make_request(
        user=SimpleNamespace(theme=""),
    )

    assert select_theme_chain(request) == ("phoenix",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_missing_session_and_user_are_supported() -> None:
    """Selection should tolerate partially initialized requests."""
    request = make_request()

    assert select_theme_chain(request) == ("phoenix",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_broken_session_falls_back_safely() -> None:
    """A failing session backend should not break theme selection."""
    request = make_request(
        session=BrokenSession(),
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("customer",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_invalid_session_theme_falls_back_safely() -> None:
    """Malformed session theme chains should be ignored."""
    request = make_request(
        session={"theme": ["preview", 123]},
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("customer",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_invalid_user_theme_falls_back_safely() -> None:
    """Malformed user theme chains should be ignored."""
    request = make_request(
        user=SimpleNamespace(theme=["customer", 123]),
    )

    assert select_theme_chain(request) == ("phoenix",)


@override_settings(
    THEMEKIT_THEME="phoenix",
    THEMEKIT_SELECTOR="tests.test_selectors.custom_selector",
)
def test_custom_selector_replaces_default_selection() -> None:
    """A configured selector should control request theme selection."""
    request = make_request(
        session={"theme": "preview"},
        user=SimpleNamespace(theme="customer"),
    )

    assert select_theme_chain(request) == ("tenant",)


@override_settings(
    THEMEKIT_SELECTOR="tests.test_selectors.custom_chain_selector",
)
def test_custom_selector_may_return_theme_chain() -> None:
    """Custom selectors should support ordered fallback chains."""
    request = make_request()

    assert select_theme_chain(request) == ("tenant", "phoenix")


@override_settings(
    THEMEKIT_THEME="phoenix",
    THEMEKIT_SELECTOR="tests.test_selectors.empty_selector",
)
def test_custom_selector_may_disable_theme() -> None:
    """An empty selector result should intentionally disable theming."""
    request = make_request()

    assert select_theme_chain(request) == ()


@override_settings(
    THEMEKIT_THEME="phoenix",
    THEMEKIT_SESSION_KEY="ui_theme",
)
def test_custom_session_key_is_used() -> None:
    """Selection should honor the configured session key."""
    request = make_request(
        session={
            "theme": "ignored",
            "ui_theme": "preview",
        },
    )

    assert select_theme_chain(request) == ("preview",)


@override_settings(
    THEMEKIT_THEME="phoenix",
    THEMEKIT_USER_ATTRIBUTE="preferred_theme",
)
def test_custom_user_attribute_is_used() -> None:
    """Selection should honor the configured user attribute."""
    request = make_request(
        user=SimpleNamespace(
            theme="ignored",
            preferred_theme="customer",
        ),
    )

    assert select_theme_chain(request) == ("customer",)
