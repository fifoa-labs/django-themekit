"""
src/themekit/selectors.py

Request-aware theme selection for django-themekit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .conf import (
    ThemeValue,
    get_configured_selector,
    get_configured_theme_chain,
    get_session_theme_key,
    get_user_theme_attribute,
    normalize_theme_chain,
)

if TYPE_CHECKING:
    from django.http import HttpRequest

    from .state import ThemeChain


def _normalize_request_theme(value: Any) -> ThemeChain:
    """Normalize an untrusted request value without breaking the request."""
    try:
        theme_value: ThemeValue = value
        return normalize_theme_chain(theme_value)
    except TypeError:
        return ()


def _get_session_theme(request: HttpRequest) -> ThemeChain:
    """Return the theme chain stored in the request session."""
    session = getattr(request, "session", None)

    if session is None:
        return ()

    try:
        value = session.get(get_session_theme_key())
    except Exception:  # noqa: BLE001
        return ()

    return _normalize_request_theme(value)


def _get_user_theme(request: HttpRequest) -> ThemeChain:
    """Return the theme chain exposed by the request user."""
    user = getattr(request, "user", None)

    if user is None:
        return ()

    value = getattr(
        user,
        get_user_theme_attribute(),
        None,
    )
    return _normalize_request_theme(value)


def default_theme_selector(request: HttpRequest) -> ThemeValue:
    """Select themes using session, user, and configured-theme priority."""
    session_theme = _get_session_theme(request)

    if session_theme:
        return session_theme

    user_theme = _get_user_theme(request)

    if user_theme:
        return user_theme

    return get_configured_theme_chain()


def select_theme_chain(request: HttpRequest) -> ThemeChain:
    """Select and normalize the active theme chain for a request."""
    selector = get_configured_selector()

    value = default_theme_selector(request) if selector is None else selector(request)

    return normalize_theme_chain(value)
