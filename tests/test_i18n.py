import locale

from src.i18n import (
    SUPPORTED_UI_LANGUAGES,
    detect_system_ui_language,
    format_status,
    normalize_ui_language,
    resolve_ui_language,
    set_ui_language,
    t,
    tray_labels,
)


def test_supported_ui_languages_include_english_and_both_chinese_scripts():
    assert SUPPORTED_UI_LANGUAGES == ("en", "zh-CN", "zh-TW")


def test_normalize_ui_language_accepts_common_aliases():
    assert normalize_ui_language("en") == "en"
    assert normalize_ui_language("EN-US") == "en"
    assert normalize_ui_language("zh") == "zh-CN"
    assert normalize_ui_language("zh-CN") == "zh-CN"
    assert normalize_ui_language("zh_Hans") == "zh-CN"
    assert normalize_ui_language("zh-SG") == "zh-CN"
    assert normalize_ui_language("zhtw") == "zh-TW"
    assert normalize_ui_language("zh-TW") == "zh-TW"
    assert normalize_ui_language("zh_Hant") == "zh-TW"
    assert normalize_ui_language("zh-HK") == "zh-TW"
    assert normalize_ui_language("auto") == "auto"
    assert normalize_ui_language("unknown") is None


def test_detect_system_ui_language_maps_chinese_locales(monkeypatch):
    monkeypatch.setenv("LC_ALL", "zh_CN.UTF-8")
    monkeypatch.delenv("LANGUAGE", raising=False)
    monkeypatch.delenv("LANG", raising=False)
    monkeypatch.setattr(locale, "getlocale", lambda: ("zh_CN", "UTF-8"))

    assert detect_system_ui_language() == "zh-CN"

    monkeypatch.setenv("LC_ALL", "zh_TW.UTF-8")
    monkeypatch.setattr(locale, "getlocale", lambda: ("zh_TW", "UTF-8"))
    assert detect_system_ui_language() == "zh-TW"

    monkeypatch.setenv("LC_ALL", "en_US.UTF-8")
    monkeypatch.setattr(locale, "getlocale", lambda: ("en_US", "UTF-8"))
    assert detect_system_ui_language() == "en"


def test_resolve_ui_language_prefers_explicit_setting_over_locale(monkeypatch):
    monkeypatch.setenv("LC_ALL", "zh_CN.UTF-8")
    monkeypatch.setattr(locale, "getlocale", lambda: ("zh_CN", "UTF-8"))

    assert resolve_ui_language("en") == "en"
    assert resolve_ui_language("zh-TW") == "zh-TW"
    assert resolve_ui_language("auto") == "zh-CN"
    assert resolve_ui_language("not-a-language") == "zh-CN"


def test_tray_labels_accept_simplified_chinese_aliases():
    assert tray_labels("zh-Hans")["toggle"] == "启动／停止"
    assert tray_labels("zh")["preview"] == "预览窗口"


def test_tray_labels_are_localized_for_simplified_chinese():
    labels = tray_labels("zh-CN")

    assert labels["toggle"] == "启动／停止"
    assert labels["preview"] == "预览窗口"
    assert labels["language"] == "语言"
    assert labels["quit"] == "退出"
    assert labels["stopped"] == "已停止"
    assert labels["follow_system"] == "跟随系统"


def test_tray_labels_keep_english_and_traditional_chinese():
    english = tray_labels("en")
    traditional = tray_labels("zh-TW")

    assert english["toggle"] == "Start / Stop"
    assert english["preview"] == "Preview window"
    assert english["quit"] == "Quit"
    assert traditional["toggle"] == "啟動／停止"
    assert traditional["preview"] == "預覽視窗"
    assert traditional["quit"] == "結束"


def test_translate_uses_active_language_and_falls_back_to_english():
    set_ui_language("zh-CN")
    try:
        assert t("menu.toggle") == "启动／停止"
    finally:
        set_ui_language("en")

    assert t("menu.toggle") == "Start / Stop"
    assert t("missing.key") == "missing.key"


def test_format_status_localizes_runtime_tooltip_text():
    assert format_status("Stopped", "zh-CN") == "已停止"
    assert format_status("Starting", "zh-CN") == "启动中"
    assert format_status("NO_WINDOW: NO_WINDOW", "zh-CN") == "未找到窗口"
    assert format_status("FISHING: FISHING", "zh-CN") == "钓鱼中"
    assert format_status("SEARCHING: PRESS_F", "zh-CN") == "搜索中：抛竿"
    assert format_status("Stopped", "zh-TW") == "已停止"
    assert format_status("FISHING: FISHING", "zh-TW") == "釣魚中"
    assert format_status("Stopped", "en") == "Stopped"
    assert format_status("FISHING: FISHING", "en") == "Fishing"
