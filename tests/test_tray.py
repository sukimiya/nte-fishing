import ctypes

from src.i18n import set_ui_language
from src.tray import _configure_call_next_hook, tray_menu_labels


def test_call_next_hook_uses_pointer_sized_lparam():
    function = ctypes.CFUNCTYPE(
        ctypes.c_ssize_t,
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_uint,
        ctypes.c_ssize_t,
    )(lambda _hook, _code, _message, pointer: pointer)

    configured = _configure_call_next_hook(function)

    assert configured.restype is ctypes.c_ssize_t
    assert configured.argtypes[-1] is ctypes.c_ssize_t


def test_tray_menu_labels_follow_simplified_chinese():
    set_ui_language("zh-CN")
    try:
        labels = tray_menu_labels()
    finally:
        set_ui_language("en")

    assert labels["toggle"] == "启动／停止"
    assert labels["preview"] == "预览窗口"
    assert labels["language"] == "语言"
    assert labels["quit"] == "退出"
    assert labels["tooltip"] == "NTE Fishing Bot - 已停止"


def test_tray_menu_labels_keep_english_and_traditional_chinese():
    set_ui_language("en")
    english = tray_menu_labels()
    set_ui_language("zh-TW")
    try:
        traditional = tray_menu_labels()
    finally:
        set_ui_language("en")

    assert english["toggle"] == "Start / Stop"
    assert english["quit"] == "Quit"
    assert traditional["toggle"] == "啟動／停止"
    assert traditional["preview"] == "預覽視窗"
    assert traditional["quit"] == "結束"
