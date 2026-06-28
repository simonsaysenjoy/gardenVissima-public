
import gettext
import pandas as pd
from pathlib import Path

_LOCALES_DIR = Path(__file__).parent.parent / "locales"


def get_translator(lang: str):
    """Return a gettext translation function for the given language code."""
    if lang == "en":
        return gettext.gettext
    try:
        t = gettext.translation("messages", localedir=_LOCALES_DIR, languages=[lang])
        return t.gettext
    except FileNotFoundError:
        return gettext.gettext


def fmt_time(seconds: float) -> str:
    """Convert seconds to skiing display format: M:SS.hh"""
    if pd.isna(seconds):
        return ""
    m = int(seconds) // 60
    s = seconds - m * 60
    return f"{m}:{s:05.2f}"


def fmt_delta(seconds: float) -> str:
    """Format a time gap: +M:SS.hh (0:00.00 for the leader)."""
    if pd.isna(seconds):
        return ""
    m = int(seconds) // 60
    s = seconds - m * 60
    prefix = "+" if seconds > 0 else ""
    return f"{prefix}{m}:{s:05.2f}"