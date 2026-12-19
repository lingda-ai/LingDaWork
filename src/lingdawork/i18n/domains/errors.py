"""``errors.*`` — API / LingDaWorkError messages."""

from __future__ import annotations

from lingdawork.i18n.loader import tr
from lingdawork.infra.utils.locale import Locale

__all__ = ["error_message"]


def error_message(code: str, locale: str | Locale = "en", **kwargs: object) -> str:
    return tr(f"errors.{code}", locale, **kwargs)
