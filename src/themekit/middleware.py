"""
src/themekit/middleware.py

Request middleware for selecting and activating ThemeKit themes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Generic, TypeVar

from django.http import HttpRequest, HttpResponseBase

from .conf import debug_header_is_enabled
from .selectors import select_theme_chain
from .state import (
    get_current_theme,
    get_current_theme_chain,
    reset_current_theme,
    set_current_theme,
)

if TYPE_CHECKING:
    from collections.abc import Callable


class ThemedHttpRequest(HttpRequest):
    """HTTP request carrying ThemeKit's resolved theme state."""

    theme: str | None
    theme_chain: tuple[str, ...]


ResponseType = TypeVar("ResponseType", bound=HttpResponseBase)


class ThemeMiddleware(Generic[ResponseType]):
    """Select and activate the theme chain for each request."""

    def __init__(
        self,
        get_response: Callable[[ThemedHttpRequest], ResponseType],
    ) -> None:
        """Store the next callable in Django's middleware chain."""
        self.get_response = get_response

    def __call__(self, request: ThemedHttpRequest) -> ResponseType:
        """Activate request theme state while processing the response."""
        token = set_current_theme(select_theme_chain(request))

        request.theme = get_current_theme()
        request.theme_chain = get_current_theme_chain()

        try:
            response = self.get_response(request)

            if debug_header_is_enabled() and request.theme_chain:
                response["X-ThemeKit-Theme"] = request.theme or ""
                response["X-ThemeKit-Chain"] = ",".join(request.theme_chain)

            return response
        finally:
            reset_current_theme(token)
