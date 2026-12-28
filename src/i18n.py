"""UI language selection and localized tray/status strings."""

from __future__ import annotations

import ctypes
import locale
import os
import sys
from typing import Final


SUPPORTED_UI_LANGUAGES: Final = ("en", "zh-CN", "zh-TW")

_ALIASES: Final = {
    "auto": "auto",
    "system": "auto",
    "default": "auto",
    "en": "en",
    "en-us": "en",
    "en-gb": "en",
    "english": "en",
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-hans": "zh-CN",
    "zh-sg": "zh-CN",
    "cn": "zh-CN",
    "chs": "zh-CN",
    "zhtw": "zh-TW",
    "zh-tw": "zh-TW",
    "zh-hant": "zh-TW",
    "zh-hk": "zh-TW",
    "zh-mo": "zh-TW",
    "tw": "zh-TW",
    "cht": "zh-TW",
}

_CATALOGS: Final = {
    "en": {
        "app.name": "NTE Fishing Bot",
        "menu.toggle": "Start / Stop",
        "menu.preview": "Preview window",
        "menu.language": "Language",
        "menu.quit": "Quit",
        "menu.follow_system": "Follow system",
        "status.stopped": "Stopped",
    },
    "zh-CN": {
        "app.name": "NTE Fishing Bot",
        "menu.toggle": "启动／停止",
        "menu.preview": "预览窗口",
        "menu.language": "语言",
        "menu.quit": "退出",
        "menu.follow_system": "跟随系统",
        "status.stopped": "已停止",
    },
    "zh-TW": {
        "app.name": "NTE Fishing Bot",
        "menu.toggle": "啟動／停止",
        "menu.preview": "預覽視窗",
        "menu.language": "語言",
        "menu.quit": "結束",
        "menu.follow_system": "跟隨系統",
        "status.stopped": "已停止",
    },
}

_STATUS_TEXT: Final = {
    "en": {
        "Stopped": "Stopped",
        "Starting": "Starting",
        "NO_WINDOW": "No window",
        "SEARCHING": "Searching",
        "FISHING": "Fishing",
        "PRESS_F": "Cast",
        "WAIT_PRESS_F": "Waiting to cast",
        "PRESS_ESCAPE": "Closing result",
        "WAIT_RESULT": "Waiting on result",
        "WAIT_HOOK": "Waiting for hook",
        "RETRY_FISHING": "Retrying",
    },
    "zh-CN": {
        "Stopped": "已停止",
        "Starting": "启动中",
        "NO_WINDOW": "未找到窗口",
        "SEARCHING": "搜索中",
        "FISHING": "钓鱼中",
        "PRESS_F": "抛竿",
        "WAIT_PRESS_F": "等待抛竿",
        "PRESS_ESCAPE": "关闭结算",
        "WAIT_RESULT": "等待结算",
        "WAIT_HOOK": "等待上钩",
        "RETRY_FISHING": "重试中",
    },
    "zh-TW": {
        "Stopped": "已停止",
        "Starting": "啟動中",
        "NO_WINDOW": "找不到視窗",
        "SEARCHING": "搜尋中",
        "FISHING": "釣魚中",
        "PRESS_F": "拋竿",
        "WAIT_PRESS_F": "等待拋竿",
        "PRESS_ESCAPE": "關閉結算",
        "WAIT_RESULT": "等待結算",
        "WAIT_HOOK": "等待上鉤",
        "RETRY_FISHING": "重試中",
    },
}

_preference = "auto"
_language: str | None = None


def normalize_ui_language(value: str | None) -> str | None:
    if value is None:
        return None
    key = value.strip().lower().replace("_", "-")
    if not key:
        return None
    if key in _ALIASES:
        return _ALIASES[key]
    prefix = key.split("-", 1)[0]
    if prefix == "en":
        return "en"
    if prefix == "zh":
        if any(token in key for token in ("tw", "hk", "mo", "hant")):
            return "zh-TW"
        return "zh-CN"
    return None


def _language_from_locale_name(name: str | None) -> str | None:
    if not name:
        return None
    raw = name.split(".", 1)[0].split("@", 1)[0].strip()
    if raw.lower() in {"c", "posix"}:
        return None
    normalized = normalize_ui_language(raw)
    if normalized in SUPPORTED_UI_LANGUAGES:
        return normalized
    return None


def _windows_ui_language() -> str | None:
    if sys.platform != "win32":
        return None
    try:
        lang_id = int(ctypes.windll.kernel32.GetUserDefaultUILanguage())
    except (AttributeError, OSError, ValueError):
        return None
    if (lang_id & 0x3FF) != 0x04:
        return "en"
    sublang = lang_id >> 10
    if sublang in {0x01, 0x03, 0x05}:
        return "zh-TW"
    return "zh-CN"


def detect_system_ui_language() -> str:
    windows = _windows_ui_language()
    if windows:
        return windows
    for key in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        value = os.environ.get(key)
        if not value:
            continue
        for part in value.split(":"):
            detected = _language_from_locale_name(part)
            if detected:
                return detected
    detected = _language_from_locale_name(locale.getlocale()[0])
    if detected:
        return detected
    return "en"


def resolve_ui_language(setting: str | None) -> str:
    normalized = normalize_ui_language(setting or "auto")
    if normalized in SUPPORTED_UI_LANGUAGES:
        return normalized
    return detect_system_ui_language()


def set_ui_language(value: str) -> str:
    global _preference, _language
    normalized = normalize_ui_language(value) or "auto"
    _preference = normalized if normalized == "auto" or normalized in SUPPORTED_UI_LANGUAGES else "auto"
    _language = resolve_ui_language(_preference)
    return _language


def get_ui_preference() -> str:
    if _language is None:
        _load_preference_from_settings()
    return _preference


def get_ui_language() -> str:
    if _language is None:
        _load_preference_from_settings()
    return _language or "en"


def _load_preference_from_settings() -> None:
    from src.settings import settings

    set_ui_language(settings.ui_language)


def _resolve_catalog_language(language: str | None) -> str:
    if language is None:
        return get_ui_language()
    normalized = normalize_ui_language(language)
    if normalized in SUPPORTED_UI_LANGUAGES:
        return normalized
    return "en"


def t(key: str, language: str | None = None) -> str:
    lang = _resolve_catalog_language(language)
    catalog = _CATALOGS.get(lang, _CATALOGS["en"])
    return catalog.get(key) or _CATALOGS["en"].get(key) or key


def tray_labels(language: str | None = None) -> dict[str, str]:
    lang = _resolve_catalog_language(language)
    return {
        "toggle": t("menu.toggle", lang),
        "preview": t("menu.preview", lang),
        "language": t("menu.language", lang),
        "quit": t("menu.quit", lang),
        "follow_system": t("menu.follow_system", lang),
        "stopped": t("status.stopped", lang),
        "app_name": t("app.name", lang),
    }


def format_status(raw: str, language: str | None = None) -> str:
    lang = _resolve_catalog_language(language)
    table = _STATUS_TEXT.get(lang, _STATUS_TEXT["en"])
    text = (raw or "").strip()
    if not text:
        return table["Stopped"]
    if text in table:
        return table[text]
    if ":" in text:
        state, detail = (part.strip() for part in text.split(":", 1))
        state_text = table.get(state, state)
        if not detail or detail == state:
            return state_text
        detail_text = table.get(detail, detail)
        separator = "：" if lang.startswith("zh") else ": "
        return f"{state_text}{separator}{detail_text}"
    return text
