"""
tests/test_middleware.py

Tests for ThemeKit's request middleware.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.backends.signed_cookies import SessionStore
from django.http import HttpResponse
from django.test import RequestFactory, override_settings

from themekit.middleware import ThemedHttpRequest, ThemeMiddleware
from themekit.state import (
    clear_current_theme,
    get_current_theme,
    get_current_theme_chain,
    set_current_theme,
)

if TYPE_CHECKING:
    from collections.abc import Iterator


class ThemedAnonymousUser(AnonymousUser):
    """Anonymous test user exposing a ThemeKit theme attribute."""

    theme: str | list[str] | None = None


@pytest.fixture(autouse=True)
def clear_theme_state() -> Iterator[None]:
    """Prevent active theme state from leaking between tests."""
    clear_current_theme()

    try:
        yield
    finally:
        clear_current_theme()


def make_request() -> ThemedHttpRequest:
    """Create a request suitable for ThemeKit middleware tests."""
    request = RequestFactory().get("/")
    request.session = SessionStore()
    request.user = AnonymousUser()

    return request  # type: ignore[return-value]


@override_settings(THEMEKIT_THEME="phoenix")
def test_middleware_activates_configured_theme() -> None:
    """The configured theme should be active during request processing."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert get_current_theme() == "phoenix"
        assert get_current_theme_chain() == ("phoenix",)
        assert themed_request.theme == "phoenix"
        assert themed_request.theme_chain == ("phoenix",)

        return HttpResponse("ok")

    response = ThemeMiddleware(get_response)(request)

    assert response.content == b"ok"


@override_settings(THEMEKIT_THEME=["customer", "phoenix"])
def test_middleware_exposes_theme_chain_on_request() -> None:
    """The middleware should expose the resolved chain on the request."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "customer"
        assert themed_request.theme_chain == ("customer", "phoenix")

        return HttpResponse("ok")

    ThemeMiddleware(get_response)(request)


def test_middleware_supports_empty_theme_chain() -> None:
    """A request without a selected theme should remain unthemed."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert get_current_theme() is None
        assert get_current_theme_chain() == ()
        assert themed_request.theme is None
        assert themed_request.theme_chain == ()

        return HttpResponse("ok")

    ThemeMiddleware(get_response)(request)


@override_settings(THEMEKIT_THEME="phoenix")
def test_middleware_restores_previous_state() -> None:
    """Request processing should restore the preceding execution context."""
    set_current_theme("outer")
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "phoenix"
        assert get_current_theme() == "phoenix"

        return HttpResponse("ok")

    ThemeMiddleware(get_response)(request)

    assert get_current_theme() == "outer"
    assert get_current_theme_chain() == ("outer",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_middleware_restores_state_after_exception() -> None:
    """Theme state should be restored when request processing fails."""
    set_current_theme("outer")
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "phoenix"

        msg = "response failed"
        raise RuntimeError(msg)

    middleware = ThemeMiddleware(get_response)

    with pytest.raises(RuntimeError, match="response failed"):
        middleware(request)

    assert get_current_theme() == "outer"
    assert get_current_theme_chain() == ("outer",)


@override_settings(THEMEKIT_THEME="phoenix")
def test_session_theme_is_exposed_on_request() -> None:
    """The middleware should expose a selected session theme."""
    request = make_request()
    request.session["theme"] = "preview"

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "preview"
        assert themed_request.theme_chain == ("preview",)

        return HttpResponse("ok")

    ThemeMiddleware(get_response)(request)


@override_settings(THEMEKIT_THEME="phoenix")
def test_user_theme_is_exposed_on_request() -> None:
    """The middleware should expose a selected user theme."""
    request = make_request()
    user = ThemedAnonymousUser()
    user.theme = "customer"
    request.user = user

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "customer"
        assert themed_request.theme_chain == ("customer",)

        return HttpResponse("ok")

    ThemeMiddleware(get_response)(request)


@override_settings(
    THEMEKIT_THEME=["customer", "phoenix"],
    THEMEKIT_DEBUG_HEADER=True,
)
def test_middleware_adds_debug_headers() -> None:
    """Enabled debug headers should expose the selected theme chain."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme == "customer"
        return HttpResponse("ok")

    response = ThemeMiddleware(get_response)(request)

    assert response["X-ThemeKit-Theme"] == "customer"
    assert response["X-ThemeKit-Chain"] == "customer,phoenix"


@override_settings(THEMEKIT_THEME="phoenix")
def test_middleware_omits_debug_headers_by_default() -> None:
    """Debug headers should not appear unless explicitly enabled."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        return HttpResponse(themed_request.theme or "")

    response = ThemeMiddleware(get_response)(request)

    assert "X-ThemeKit-Theme" not in response
    assert "X-ThemeKit-Chain" not in response


@override_settings(THEMEKIT_DEBUG_HEADER=True)
def test_middleware_omits_debug_headers_without_theme() -> None:
    """Empty theme state should not produce empty debug headers."""
    request = make_request()

    def get_response(themed_request: ThemedHttpRequest) -> HttpResponse:
        assert themed_request.theme is None
        return HttpResponse("ok")

    response = ThemeMiddleware(get_response)(request)

    assert "X-ThemeKit-Theme" not in response
    assert "X-ThemeKit-Chain" not in response
