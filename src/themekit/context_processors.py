"""
src/themekit/context_processors.py

Template context values for the active ThemeKit theme.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

from .state import get_active_theme, get_active_theme_chain

if TYPE_CHECKING:
    from django.http import HttpRequest


class ThemeContext(TypedDict):
    """Template context exposed by ThemeKit."""

    theme: str | None
    theme_chain: tuple[str, ...]


def theme(request: HttpRequest) -> ThemeContext:
    """Expose the active theme and fallback chain to templates."""
    del request

    return {
        "theme": get_active_theme(),
        "theme_chain": get_active_theme_chain(),
    }
