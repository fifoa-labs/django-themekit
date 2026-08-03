"""
src/themekit/state.py

Request-local storage for the active ThemeKit theme chain.
"""

from __future__ import annotations

from contextvars import ContextVar, Token

from .conf import ThemeValue, get_configured_theme_chain, normalize_theme_chain

ThemeChain = tuple[str, ...]

_current_theme_chain: ContextVar[ThemeChain] = ContextVar(
    "themekit_current_theme_chain",
    default=(),
)


def get_current_theme_chain() -> ThemeChain:
    """Return the active theme chain for the current execution context."""
    return _current_theme_chain.get()


def get_current_theme() -> str | None:
    """Return the highest-priority active theme, if one is set."""
    chain = get_current_theme_chain()
    return chain[0] if chain else None


def set_current_theme(value: ThemeValue) -> Token[ThemeChain]:
    """Set the active theme chain and return a token for restoring it."""
    chain = normalize_theme_chain(value)
    return _current_theme_chain.set(chain)


def reset_current_theme(token: Token[ThemeChain]) -> None:
    """Restore the theme state represented by a previous context token."""
    _current_theme_chain.reset(token)


def clear_current_theme() -> None:
    """Clear the active theme chain in the current execution context."""
    _current_theme_chain.set(())


def get_active_theme_chain() -> ThemeChain:
    """Return request-local themes or the configured theme chain."""
    current = get_current_theme_chain()

    if current:
        return current

    return get_configured_theme_chain()


def get_active_theme() -> str | None:
    """Return the highest-priority active or configured theme."""
    chain = get_active_theme_chain()
    return chain[0] if chain else None
