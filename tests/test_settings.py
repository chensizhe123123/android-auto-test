"""Settings 用例（TC-11 / TC-12 / TC-14 / TC-15）。"""
import time

from uiautomator2 import Device

from pages.base_page import BasePage
from pages.settings_page import SettingsPage


def test_tc11_enable_dark_theme(app: Device):
    """TC-11：勾选 Use Dark Theme 后开关状态变为开启。"""
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"
    page.set_checked("Use Dark Theme", True)
    assert page.is_checked("Use Dark Theme"), "勾选后状态未变为开启"
    app.screenshot("reports/tc11_dark_theme.png")


def test_tc12_disable_dark_theme(app: Device):
    """TC-12：取消 Use Dark Theme 后开关状态恢复关闭。"""
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"
    page.set_checked("Use Dark Theme", False)
    assert not page.is_checked("Use Dark Theme"), "取消后状态未恢复关闭"
    app.screenshot("reports/tc12_light_theme.png")


def test_tc14_coordinate_format_dms(app: Device):
    """TC-14：坐标格式切换为度分秒并持久化。

    说明：Status 页坐标数值未暴露在控件树中（自定义绘制），
    因此断言"设置项状态已切换为 DMS"，显示效果以截图留证。
    """
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"

    dms = "Degrees, Minutes, Decimal Seconds"
    assert page.open_dialog("Coordinate format", dms), "坐标格式弹窗未出现预期选项"
    app(text=dms).click()
    time.sleep(1)

    page.click_row("Coordinate format")
    assert page.option_checked(dms), "坐标格式未切换为度分秒"
    app.screenshot("reports/tc14_coordinate_format.png")
    app.press("back")


def test_tc15_distance_units_feet(app: Device):
    """TC-15：距离单位改为英尺后，Status 页高度以 ft 显示；结束后还原为米。"""
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"

    assert page.open_dialog("Preferred distance units", "Feet"), \
        "距离单位弹窗未出现 Feet 选项"
    app(text="Feet").click()
    time.sleep(1)
    app.press("back")
    base.goto("Status")
    assert base.wait_title("Status"), "返回 Status 页失败"
    assert base.poll(r"\d+\.\d+ ft", timeout=10) is not None, "Status 页高度未以 ft 显示"
    app.screenshot("reports/tc15_distance_units_feet.png")

    # 还原默认单位，避免污染后续用例
    base.goto("Settings")
    assert page.open_dialog("Preferred distance units", "Meters"), \
        "还原单位时未出现 Meters 选项"
    app(text="Meters").click()
    time.sleep(1)


def test_tc13_keep_screen_on_toggle(app: Device):
    """TC-13：Keep Screen On 勾选状态随点击正确切换。

    说明：真实"屏幕常亮"效果需要读系统电源/屏幕超时状态才能断言，
    自动化里不做这层校验，只断言 CheckBox 的 checked 属性与操作一致，
    常亮效果以截图留证（与 TC-14 处理坐标格式显示的做法一致）。
    """
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"

    page.set_checked("Keep Screen On", False)
    assert not page.is_checked("Keep Screen On"), "取消勾选后状态未变为关闭"
    page.set_checked("Keep Screen On", True)
    assert page.is_checked("Keep Screen On"), "重新勾选后状态未变为开启"
    app.screenshot("reports/tc13_keep_screen_on.png")
