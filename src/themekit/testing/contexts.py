"""
src/themekit/testing/contexts.py

Context managers for testing ThemeKit integrations.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING

from django.test import override_settings

from themekit.conf import ThemeValue, normalize_theme_chain

if TYPE_CHECKING:
    from collections.abc import Iterator

    from django.http import HttpRequest

_test_theme_chain: ContextVar[tuple[str, ...]] = ContextVar(
    "themekit_test_theme_chain",
    default=(),
)


def _select_test_theme(request: HttpRequest) -> tuple[str, ...]:
    """Return the theme chain selected by the active test context."""
    del request
    return _test_theme_chain.get()


@contextmanager
def use_theme(theme: ThemeValue) -> Iterator[None]:
    """Force a ThemeKit theme chain while executing a test context."""
    chain = normalize_theme_chain(theme)
    token = _test_theme_chain.set(chain)

    try:
        with override_settings(
            THEMEKIT_SELECTOR="themekit.testing.contexts._select_test_theme",
        ):
            yield
    finally:
        _test_theme_chain.reset(token)
