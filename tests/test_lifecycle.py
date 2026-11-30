"""进程生命周期用例（TC-21 / TC-22）。

这两条都需要"杀进程再启动"，与 conftest 里 app fixture 的冷启动不冲突：
fixture 只负责每条用例开始前把 App 拉到干净状态，用例内部再自行重启一次。
"""
import time

from uiautomator2 import Device

from pages.base_page import BasePage, PKG, dismiss_anr
from pages.settings_page import SettingsPage

TOOLBAR_TIMEOUT = 25


def _wait_toolbar(app, timeout=TOOLBAR_TIMEOUT):
    """等主界面工具栏出现（重启后可能先停在任意恢复页面）。"""
    base = BasePage(app)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if base.gps_switch().exists(timeout=1):
                return base
        except Exception:
            pass
        dismiss_anr(app)
        time.sleep(0.5)
    return None


def test_tc21_autostart_gnss_off_survives_restart(app: Device):
    """TC-21：取消勾选 Auto-Start GNSS 后重启，GNSS 不自动开启且设置持久化。"""
    base = BasePage(app)
    base.goto("Settings")
    page = SettingsPage(app)
    assert page.wait_loaded(), "未进入 Settings 页"

    page.set_checked("Auto-Start GNSS", False)
    assert not page.is_checked("Auto-Start GNSS"), "取消勾选 Auto-Start GNSS 失败"

    app.app_stop(PKG)
    time.sleep(1)
    app.app_start(PKG)
    time.sleep(6)

    base2 = _wait_toolbar(app)
    assert base2 is not None, "重启后主界面工具栏未出现"
    assert not base2.gps_on(), "关闭自启动后重启，GPS 开关仍为开启状态"

    # 设置持久化：重新进 Settings，该选项应仍未勾选
    base2.goto("Settings")
    page2 = SettingsPage(app)
    assert page2.wait_loaded(), "重启后未进入 Settings 页"
    assert not page2.is_checked("Auto-Start GNSS"), "重启后 Auto-Start GNSS 勾选状态丢失"

    # 还原现场，避免污染后续用例
    page2.set_checked("Auto-Start GNSS", True)
    app.press("back")
    time.sleep(1.5)
    base3 = _wait_toolbar(app)
    if base3 is not None:
        base3.set_gps(True)
    app.screenshot("reports/tc21_autostart_off.png")


def test_tc22_restore_last_page_on_cold_start(app: Device):
    """TC-22：停在 Accuracy 页后杀进程重启，应恢复上次所在页面。

    实测为产品设计行为（导航位置持久化），不是缺陷。
    """
    base = BasePage(app)
    base.goto("Accuracy")
    assert base.wait_title("Accuracy"), "未进入 Accuracy 页"

    app.app_stop(PKG)
    time.sleep(1)
    app.app_start(PKG)
    time.sleep(6)

    assert base.wait_title("Accuracy", timeout=25), "冷启动未恢复上次所在的 Accuracy 页"
    app.screenshot("reports/tc22_restore_accuracy.png")
