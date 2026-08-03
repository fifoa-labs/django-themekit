"""
src/themekit/checks.py

Django system checks for ThemeKit configuration.
"""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.core.checks import Error, Tags, Warning, register  # noqa: A004

from .conf import (
    get_configured_selector,
    get_configured_theme_chain,
    get_session_theme_key,
    get_user_theme_attribute,
)

THEMED_LOADER_PATH = "themekit.loaders.ThemedLoader"


def _contains_themed_loader(loaders: Any) -> bool:
    """Return whether a loader configuration contains ThemeKit."""
    if not isinstance(loaders, list):
        return False

    for loader in loaders:
        if loader == THEMED_LOADER_PATH:
            return True

        if isinstance(loader, tuple) and loader and loader[0] == THEMED_LOADER_PATH:
            return True

    return False


@register(Tags.templates)
def check_themekit_configuration(
    app_configs: object | None = None,
    **kwargs: object,
) -> list[Error | Warning]:
    """Validate ThemeKit's Django configuration."""
    del app_configs, kwargs

    messages: list[Error | Warning] = []

    for backend in getattr(settings, "TEMPLATES", []):
        options = backend.get("OPTIONS", {})
        loaders = options.get("loaders")

        if not _contains_themed_loader(loaders):
            continue

        if backend.get("APP_DIRS", False):
            messages.append(
                Error(
                    "ThemeKit requires APP_DIRS=False when loaders are explicit.",
                    id="themekit.E001",
                ),
            )

        for loader in loaders:
            if loader != THEMED_LOADER_PATH:
                continue

            messages.append(
                Error(
                    "ThemedLoader must be configured with wrapped loaders.",
                    hint=(
                        "Use the tuple form and provide Django's filesystem "
                        "and app-directories loaders."
                    ),
                    id="themekit.E002",
                ),
            )

    validators = (
        get_configured_theme_chain,
        get_configured_selector,
        get_session_theme_key,
        get_user_theme_attribute,
    )

    for validator in validators:
        try:
            validator()
        except (ImportError, TypeError, ValueError) as exc:
            messages.append(
                Error(
                    str(exc),
                    id="themekit.E003",
                ),
            )

    middleware = getattr(settings, "MIDDLEWARE", [])

    if (
        "themekit.middleware.ThemeMiddleware" in middleware
        and "django.contrib.sessions.middleware.SessionMiddleware" not in middleware
    ):
        messages.append(
            Warning(
                "ThemeMiddleware is configured without SessionMiddleware.",
                hint=(
                    "Add SessionMiddleware before ThemeMiddleware, or use "
                    "a custom selector that does not depend on sessions."
                ),
                id="themekit.W001",
            ),
        )

    return messages
