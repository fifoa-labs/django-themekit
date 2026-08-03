"""
tests/test_checks.py

Tests for ThemeKit's Django system checks.
"""

from __future__ import annotations

from django.core.checks import Error, Warning  # noqa: A004
from django.test import override_settings

from themekit.checks import check_themekit_configuration


def valid_templates() -> list[dict[str, object]]:
    """Return a valid ThemeKit template configuration."""
    return [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": [
                    (
                        "themekit.loaders.ThemedLoader",
                        [
                            "django.template.loaders.filesystem.Loader",
                            "django.template.loaders.app_directories.Loader",
                        ],
                    ),
                ],
            },
        },
    ]


@override_settings(TEMPLATES=[])
def test_check_accepts_projects_without_themekit_loader() -> None:
    """ThemeKit should not require projects to install its loader."""
    assert check_themekit_configuration() == []


@override_settings(TEMPLATES=valid_templates())
def test_check_accepts_valid_configuration() -> None:
    """A valid ThemeKit configuration should pass system checks."""
    assert check_themekit_configuration() == []


@override_settings(
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
            "OPTIONS": {
                "loaders": [
                    (
                        "themekit.loaders.ThemedLoader",
                        [
                            "django.template.loaders.filesystem.Loader",
                        ],
                    ),
                ],
            },
        },
    ],
)
def test_check_rejects_app_dirs_with_explicit_loader() -> None:
    """ThemeKit should report incompatible APP_DIRS configuration."""
    messages = check_themekit_configuration()

    assert (
        Error(
            "ThemeKit requires APP_DIRS=False when loaders are explicit.",
            id="themekit.E001",
        )
        in messages
    )


@override_settings(
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": [
                    "themekit.loaders.ThemedLoader",
                ],
            },
        },
    ],
)
def test_check_requires_wrapped_loaders() -> None:
    """ThemedLoader should require its tuple configuration."""
    messages = check_themekit_configuration()

    assert any(message.id == "themekit.E002" for message in messages)


@override_settings(THEMEKIT_SESSION_KEY="")
def test_check_reports_invalid_setting() -> None:
    """Invalid ThemeKit settings should become check errors."""
    messages = check_themekit_configuration()

    assert any(message.id == "themekit.E003" for message in messages)


@override_settings(
    MIDDLEWARE=[
        "themekit.middleware.ThemeMiddleware",
    ],
)
def test_check_warns_without_session_middleware() -> None:
    """The default selector normally expects session middleware."""
    messages = check_themekit_configuration()

    assert (
        Warning(
            "ThemeMiddleware is configured without SessionMiddleware.",
            hint=(
                "Add SessionMiddleware before ThemeMiddleware, or use "
                "a custom selector that does not depend on sessions."
            ),
            id="themekit.W001",
        )
        in messages
    )


def test_check_ignores_non_list_loader_configuration() -> None:
    """Non-list loader values should not be treated as ThemeKit config."""
    templates = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": None,
            },
        },
    ]

    with override_settings(TEMPLATES=templates):
        assert check_themekit_configuration() == []


def test_check_ignores_unrelated_loader_entries() -> None:
    """Ordinary Django loaders should not trigger ThemeKit checks."""
    templates = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": [
                    "django.template.loaders.filesystem.Loader",
                ],
            },
        },
    ]

    with override_settings(TEMPLATES=templates):
        assert check_themekit_configuration() == []


def test_check_detects_direct_themed_loader_string() -> None:
    """The unsupported direct loader form should produce E002."""
    templates = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
            "OPTIONS": {
                "loaders": [
                    "themekit.loaders.ThemedLoader",
                    "django.template.loaders.filesystem.Loader",
                ],
            },
        },
    ]

    with override_settings(TEMPLATES=templates):
        messages = check_themekit_configuration()

    assert any(message.id == "themekit.E002" for message in messages)


def test_check_accepts_backend_without_options() -> None:
    """Template backends without loader options should be ignored."""
    templates = [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": False,
        },
    ]

    with override_settings(TEMPLATES=templates):
        assert check_themekit_configuration() == []
