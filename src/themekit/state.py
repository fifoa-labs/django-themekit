"""
src/themekit/state.py

Request-local storage for the active ThemeKit theme chain.
"""

from __future__ import annotations

from contextvars import ContextVar, Token

from .conf import (
    ThemeValue,
    get_configured_theme_chain,
    normalize_theme_chain,
)

ThemeChain = tuple[str, ...]
ThemeState = ThemeChain | None

_current_theme_chain: ContextVar[ThemeState] = ContextVar(
    "themekit_current_theme_chain",
    default=None,
)


def get_current_theme_chain() -> ThemeChain:
    """Return the current request-local theme chain."""
    chain = _current_theme_chain.get()
    return chain if chain is not None else ()


def get_current_theme() -> str | None:
    """Return the highest-priority current theme, if one is set."""
    chain = get_current_theme_chain()
    return chain[0] if chain else None


def set_current_theme(value: ThemeValue) -> Token[ThemeState]:
    """Set the request-local theme chain and return a restoration token."""
    chain = normalize_theme_chain(value)
    return _current_theme_chain.set(chain)


def reset_current_theme(token: Token[ThemeState]) -> None:
    """Restore the theme state represented by a previous context token."""
    _current_theme_chain.reset(token)


def clear_current_theme() -> None:
    """Remove request-local theme selection from the current context."""
    _current_theme_chain.set(None)


def get_active_theme_chain() -> ThemeChain:
    """Return request-local themes or fall back to configured themes."""
    current = _current_theme_chain.get()

    if current is not None:
        return current

    return get_configured_theme_chain()


def get_active_theme() -> str | None:
    """Return the highest-priority active or configured theme."""
    chain = get_active_theme_chain()
    return chain[0] if chain else None
