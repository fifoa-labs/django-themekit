"""
src/themekit/__init__.py

Public API for django-themekit.
"""

from __future__ import annotations

from .middleware import ThemedHttpRequest, ThemeMiddleware
from .state import (
    get_active_theme,
    get_active_theme_chain,
    get_current_theme,
    get_current_theme_chain,
)

__all__ = [
    "ThemeMiddleware",
    "ThemedHttpRequest",
    "get_active_theme",
    "get_active_theme_chain",
    "get_current_theme",
    "get_current_theme_chain",
]
