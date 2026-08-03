"""
src/themekit/conf.py

Typed access to django-themekit's Django settings.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Final, TypeAlias, cast

from django.conf import settings
from django.http import HttpRequest
from django.utils.module_loading import import_string

ThemeValue: TypeAlias = str | Sequence[str] | None
ThemeSelector: TypeAlias = Callable[[HttpRequest], ThemeValue]

THEME_SETTING: Final = "THEMEKIT_THEME"
SELECTOR_SETTING: Final = "THEMEKIT_SELECTOR"
DEBUG_HEADER_SETTING: Final = "THEMEKIT_DEBUG_HEADER"
DISABLE_ERROR_TEMPLATES_SETTING: Final = "THEMEKIT_DISABLE_ERROR_TEMPLATES"
SESSION_KEY_SETTING: Final = "THEMEKIT_SESSION_KEY"
USER_ATTRIBUTE_SETTING: Final = "THEMEKIT_USER_ATTRIBUTE"


def _get_nonempty_string_setting(
    setting_name: str,
    default: str,
) -> str:
    """Return a non-empty string setting."""
    value = getattr(settings, setting_name, default)

    if not isinstance(value, str):
        msg = f"{setting_name} must be a string."
        raise TypeError(msg)

    value = value.strip()

    if not value:
        msg = f"{setting_name} must not be empty."
        raise ValueError(msg)

    return value


def get_session_theme_key() -> str:
    """Return the session key used for theme selection."""
    return _get_nonempty_string_setting(
        SESSION_KEY_SETTING,
        "theme",
    )


def get_user_theme_attribute() -> str:
    """Return the user attribute used for theme selection."""
    return _get_nonempty_string_setting(
        USER_ATTRIBUTE_SETTING,
        "theme",
    )


def debug_header_is_enabled() -> bool:
    """Return whether ThemeKit debug response headers are enabled."""
    value = getattr(settings, DEBUG_HEADER_SETTING, False)

    if not isinstance(value, bool):
        msg = f"{DEBUG_HEADER_SETTING} must be a boolean."
        raise TypeError(msg)

    return value


def normalize_theme_chain(value: ThemeValue) -> tuple[str, ...]:
    """Normalize a theme setting or selector result into an ordered chain."""
    if value is None:
        return ()

    if isinstance(value, str):
        theme = value.strip()
        return (theme,) if theme else ()

    themes: list[str] = []

    for item in value:
        if not isinstance(item, str):
            msg = "Theme chains may contain only strings."
            raise TypeError(msg)

        theme = item.strip()

        if theme and theme not in themes:
            themes.append(theme)

    return tuple(themes)


def get_configured_theme_chain() -> tuple[str, ...]:
    """Return the configured theme chain."""
    value: ThemeValue = getattr(settings, THEME_SETTING, None)
    return normalize_theme_chain(value)


def get_configured_selector() -> ThemeSelector | None:
    """Return the configured theme selector, if one is defined."""
    selector_path = getattr(settings, SELECTOR_SETTING, None)

    if selector_path is None:
        return None

    if not isinstance(selector_path, str):
        msg = f"{SELECTOR_SETTING} must be a dotted Python path."
        raise TypeError(msg)

    selector_path = selector_path.strip()

    if not selector_path:
        return None

    selector = import_string(selector_path)

    if not callable(selector):
        msg = f"{SELECTOR_SETTING} must reference a callable."
        raise TypeError(msg)

    return cast("ThemeSelector", selector)


def error_templates_are_disabled() -> bool:
    """Return whether themed error-template resolution is disabled."""
    value = getattr(settings, DISABLE_ERROR_TEMPLATES_SETTING, False)

    if not isinstance(value, bool):
        msg = f"{DISABLE_ERROR_TEMPLATES_SETTING} must be a boolean."
        raise TypeError(msg)

    return value
