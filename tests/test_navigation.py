"""页面导航（对应 TC-05 / TC-06 / TC-07 / TC-08 / TC-09 / TC-10）。"""
import time

from uiautomator2 import Device

from pages.base_page import BasePage
from pages.help_page import HelpPage, OPTION_ABOUT, OPTION_WHATS_NEW
from pages.settings_page import SettingsPage


def test_tc05_status_to_sky(app: Device):
    """TC-05：Status 切到 Sky，Sky 图例正常渲染。"""
    base = BasePage(app)
    base.goto("Status")
    assert base.wait_title("Status"), "未进入 Status 页"
    base.goto("Sky")
    assert base.wait_title("Sky"), "Status -> Sky 切换失败"
    assert base.poll(r"Global Navigation Satellite Systems", timeout=10) is not None, \
        "Sky 页 10 秒内未渲染图例"


def test_tc06_sky_to_map(app: Device):
    """TC-06：Sky 切到 Map，标题变为 Map 且不再显示 Status 字段。"""
    base = BasePage(app)
    base.goto("Sky")
    assert base.wait_title("Sky"), "未进入 Sky 页"
    base.goto("Map")
    assert base.wait_title("Map"), "Sky -> Map 切换失败"
    assert base.find_text(r"^Lat:$") is None, "Map 页仍显示 Status 字段，切换异常"


def test_tc07_map_to_accuracy(app: Device):
    """TC-07：Map 切到 Accuracy，表单页正常显示。"""
    base = BasePage(app)
    base.goto("Map")
    assert base.wait_title("Map"), "未进入 Map 页"
    base.goto("Accuracy")
    assert base.wait_title("Accuracy"), "Map -> Accuracy 切换失败"
    assert base.find_text(r"Measure accuracy|SAVE") is not None, "Accuracy 页缺少表单标记"


def test_tc08_accuracy_to_settings(app: Device):
    """TC-08：Accuracy 切到 Settings，三组设置项齐全。

    实测补充：Settings 是独立 Activity（.ui.Preferences），没有抽屉也没有工具栏，
    所以不能用 wait_title 判断，改用 Activity 后缀。分组标题实测为
    Display / GNSS / Logging and Output（阶段4 用例表里记的 "Map" 与实测不符，
    其中 Map 相关的 Min. Distance 实际归在 GNSS 组下）。
    """
    base = BasePage(app)
    base.goto("Accuracy")
    assert base.wait_title("Accuracy"), "未进入 Accuracy 页"

    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings（Preferences Activity）"

    texts = [t.strip() for t in page.all_texts()]
    for group in ("Display", "GNSS"):
        assert group in texts, f"Settings 缺少分组: {group}"
    assert page.scroll_to("Logging and Output"), "Settings 未找到 Logging and Output 分组"
    app.screenshot("reports/tc08_settings_page.png")


def test_tc09_settings_to_help(app: Device):
    """TC-09：Settings 切到 Help，进入帮助页并显示被测版本号。

    实测补充：Settings 是独立 Activity，没有抽屉，用例里的"打开菜单"实际要先
    按 back 回主界面；另外抽屉点 Help 弹的是二级选择框（What's New? / About），
    点 About 才进入 HelpActivity。
    """
    base = BasePage(app)
    base.goto("Settings")
    assert SettingsPage(app).wait_loaded(), "未进入 Settings"

    app.press("back")
    time.sleep(1.5)

    help_page = HelpPage(app)
    assert help_page.open_options(), "抽屉 Help 未弹出选择框"
    opts = set(help_page.options())
    assert opts == {OPTION_WHATS_NEW, OPTION_ABOUT}, f"Help 选择框选项不符: {opts}"
    app.screenshot("reports/tc09_help_options.png")

    help_page.open_about()
    assert help_page.wait_loaded(), "未进入 HelpActivity"
    ver = help_page.version()
    assert ver is not None, "帮助页未显示版本号"
    print(f"[观测] 帮助页版本号: {ver!r}")
    app.screenshot("reports/tc09_help_page.png")


def test_tc10_help_to_status(app: Device):
    """TC-10：从 Help 返回 Status，各字段正常显示。

    实测补充：HelpActivity 无抽屉，返回同样要先 back 回主界面再走抽屉。
    """
    base = BasePage(app)
    help_page = HelpPage(app)
    assert help_page.open_options(), "抽屉 Help 未弹出选择框"
    help_page.open_about()
    assert help_page.wait_loaded(), "未进入 HelpActivity"

    assert help_page.back_to_main(), "按返回键未回到主界面"
    base.goto("Status")
    assert base.wait_title("Status"), "未能回到 Status 页"

    texts = [t.strip() for t in base.all_texts()]
    for field in ("Lat:", "Long:", "Alt:"):
        assert field in texts, f"Status 页缺少字段: {field}"
    app.screenshot("reports/tc10_status_from_help.png")

