"""
tests/test_conf.py

Tests for django-themekit's configuration helpers.
"""

from __future__ import annotations

import pytest
from django.test import override_settings

from themekit.conf import (
    debug_header_is_enabled,
    error_templates_are_disabled,
    get_configured_selector,
    get_configured_theme_chain,
    get_session_theme_key,
    get_user_theme_attribute,
    normalize_theme_chain,
)

NOT_CALLABLE = "not callable"


def sample_selector(request: object) -> str:
    """Return a fixed test theme."""
    del request
    return "phoenix"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, ()),
        ("", ()),
        ("   ", ()),
        ("phoenix", ("phoenix",)),
        (" phoenix ", ("phoenix",)),
        ([], ()),
        (["phoenix"], ("phoenix",)),
        (["custom", "phoenix"], ("custom", "phoenix")),
        ([" custom ", "", "phoenix"], ("custom", "phoenix")),
        (["custom", "custom", "phoenix"], ("custom", "phoenix")),
        (("custom", "phoenix"), ("custom", "phoenix")),
    ],
)
def test_normalize_theme_chain(
    value: str | list[str] | tuple[str, ...] | None,
    expected: tuple[str, ...],
) -> None:
    """Theme values should normalize into clean ordered tuples."""
    assert normalize_theme_chain(value) == expected


def test_normalize_theme_chain_rejects_non_string_items() -> None:
    """Theme chains should reject values other than strings."""
    with pytest.raises(TypeError, match="only strings"):
        normalize_theme_chain(["phoenix", 123])  # type: ignore[list-item]


def test_get_configured_theme_chain_without_setting() -> None:
    """An omitted theme setting should produce an empty chain."""
    assert get_configured_theme_chain() == ()


@override_settings(THEMEKIT_THEME="phoenix")
def test_get_configured_theme_chain_from_string() -> None:
    """A string setting should become a one-theme chain."""
    assert get_configured_theme_chain() == ("phoenix",)


@override_settings(THEMEKIT_THEME=["custom", "phoenix"])
def test_get_configured_theme_chain_from_sequence() -> None:
    """A sequence setting should preserve fallback order."""
    assert get_configured_theme_chain() == ("custom", "phoenix")


def test_error_templates_enabled_by_default() -> None:
    """Themed error templates should be allowed by default."""
    assert error_templates_are_disabled() is False


@override_settings(THEMEKIT_DISABLE_ERROR_TEMPLATES=True)
def test_error_templates_can_be_disabled() -> None:
    """Projects should be able to disable themed error templates."""
    assert error_templates_are_disabled() is True


@override_settings(THEMEKIT_DISABLE_ERROR_TEMPLATES="yes")
def test_error_template_setting_requires_boolean() -> None:
    """The error-template setting should reject non-boolean values."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_DISABLE_ERROR_TEMPLATES must be a boolean",
    ):
        error_templates_are_disabled()


def test_get_configured_selector_without_setting() -> None:
    """An omitted selector should use ThemeKit's built-in policy."""
    assert get_configured_selector() is None


@override_settings(
    THEMEKIT_SELECTOR="tests.test_conf.sample_selector",
)
def test_get_configured_selector_imports_callable() -> None:
    """A dotted selector path should resolve to its callable."""
    assert get_configured_selector() is sample_selector


@override_settings(THEMEKIT_SELECTOR="")
def test_get_configured_selector_accepts_empty_setting() -> None:
    """An empty selector setting should behave as unconfigured."""
    assert get_configured_selector() is None


@override_settings(THEMEKIT_SELECTOR=123)
def test_get_configured_selector_requires_dotted_path() -> None:
    """The selector setting should require a string path."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_SELECTOR must be a dotted Python path",
    ):
        get_configured_selector()


@override_settings(THEMEKIT_SELECTOR="tests.test_conf.NOT_CALLABLE")
def test_get_configured_selector_requires_callable() -> None:
    """The imported selector must be callable."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_SELECTOR must reference a callable",
    ):
        get_configured_selector()


def test_debug_header_is_disabled_by_default() -> None:
    """Debug response headers should be disabled by default."""
    assert debug_header_is_enabled() is False


@override_settings(THEMEKIT_DEBUG_HEADER=True)
def test_debug_header_can_be_enabled() -> None:
    """Projects should be able to enable debug response headers."""
    assert debug_header_is_enabled() is True


@override_settings(THEMEKIT_DEBUG_HEADER="yes")
def test_debug_header_setting_requires_boolean() -> None:
    """The debug-header setting should reject non-boolean values."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_DEBUG_HEADER must be a boolean",
    ):
        debug_header_is_enabled()


def test_session_theme_key_defaults_to_theme() -> None:
    """The default session key should preserve existing behavior."""
    assert get_session_theme_key() == "theme"


@override_settings(THEMEKIT_SESSION_KEY="ui_theme")
def test_session_theme_key_can_be_configured() -> None:
    """Projects should be able to customize the session key."""
    assert get_session_theme_key() == "ui_theme"


@override_settings(THEMEKIT_SESSION_KEY=123)
def test_session_theme_key_requires_string() -> None:
    """The session-key setting should reject non-string values."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_SESSION_KEY must be a string",
    ):
        get_session_theme_key()


@override_settings(THEMEKIT_SESSION_KEY="   ")
def test_session_theme_key_rejects_empty_string() -> None:
    """The session-key setting should require a usable name."""
    with pytest.raises(
        ValueError,
        match="THEMEKIT_SESSION_KEY must not be empty",
    ):
        get_session_theme_key()


def test_user_theme_attribute_defaults_to_theme() -> None:
    """The default user attribute should preserve existing behavior."""
    assert get_user_theme_attribute() == "theme"


@override_settings(THEMEKIT_USER_ATTRIBUTE="preferred_theme")
def test_user_theme_attribute_can_be_configured() -> None:
    """Projects should be able to customize the user attribute."""
    assert get_user_theme_attribute() == "preferred_theme"


@override_settings(THEMEKIT_USER_ATTRIBUTE=123)
def test_user_theme_attribute_requires_string() -> None:
    """The user-attribute setting should reject non-string values."""
    with pytest.raises(
        TypeError,
        match="THEMEKIT_USER_ATTRIBUTE must be a string",
    ):
        get_user_theme_attribute()


@override_settings(THEMEKIT_USER_ATTRIBUTE="")
def test_user_theme_attribute_rejects_empty_string() -> None:
    """The user-attribute setting should require a usable name."""
    with pytest.raises(
        ValueError,
        match="THEMEKIT_USER_ATTRIBUTE must not be empty",
    ):
        get_user_theme_attribute()
