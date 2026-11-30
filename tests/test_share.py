"""分享用例（TC-20）。

实测修正后的真实结构（v3.10.6 / API 34）：
1. 工具栏分享图标只在 GPS 开启时出现，GPS 关闭时工具栏只剩筛选与开关；
2. 点工具栏图标弹出的是 App 内 "Share" 弹窗（页签 LOCATION / LOG / DEVICE），
   不是系统分享面板；
3. 在 LOCATION 页再点 Share 才拉起系统分享面板（Sharing text / Copy to clipboard），
   这一步实测要 20 秒以上，阶段4 手工执行时的"卡住 / ANR"就出在这里（Issue #1）。

实测耗时（模拟器 Pixel_6 / API 34）：点工具栏分享到 Share 弹窗出现约 36 秒，
弹窗到系统面板约 20 秒。两段都按"耐心等 + 打印耗时"处理，不做秒级断言。

因此用例做两段断言，并把第二段耗时打印出来作为性能证据。第二段若弹出 ANR
对话框，用例判失败——正常路径不应出现无响应，见 Issue #1。
"""
import time

from uiautomator2 import Device

from pages.base_page import BasePage, PKG

ANR_LABELS = ("Wait", "等待")
SHEET_TEXTS = ("Sharing text", "Copy to clipboard")
TAB_TEXTS = ("LOCATION", "LOG", "DEVICE")


def _visible(app, text, timeout=0.5):
    """元素是否可见；App 阻塞时查询会抛异常，一律当"未见"。"""
    try:
        return app(text=text).exists(timeout=timeout)
    except Exception:
        return False


def _any_visible(app, texts, timeout=0.5):
    return any(_visible(app, t, timeout) for t in texts)


def test_tc20_share_from_status(app: Device):
    """TC-20：Status 页分享，两级入口都能正常打开。"""
    base = BasePage(app)
    base.goto("Status")
    assert base.wait_title("Status"), "未进入 Status 页"

    # 分享图标依赖 GPS 开启
    base.set_gps(True)
    assert base.share_button().exists(timeout=10), "GPS 开启后工具栏仍无分享按钮"
    base.share_button().click()

    deadline = time.time() + 75
    while time.time() < deadline and not _visible(app, TAB_TEXTS[0]):
        time.sleep(1)
    assert _visible(app, TAB_TEXTS[0]), "点分享后 75 秒内未弹出 App 内 Share 弹窗"
    for tab in TAB_TEXTS:
        assert _visible(app, tab), f"Share 弹窗缺少页签: {tab}"
    app.screenshot("reports/tc20_share_dialog.png")

    # 第二段：LOCATION 页点 Share，拉起系统分享面板（实测最慢的一步）
    start = time.time()
    app(resourceId=f"{PKG}:id/location_share").click()

    sheet = False
    anr = None
    deadline = time.time() + 90
    while time.time() < deadline:
        anr = next((t for t in ANR_LABELS if _visible(app, t)), None)
        if anr:
            break
        if _any_visible(app, SHEET_TEXTS):
            sheet = True
            break
        time.sleep(2)

    cost = time.time() - start
    if anr:
        app.screenshot("reports/tc20_anr_dialog.png")
        print(f"[观测] 拉起系统分享面板时出现 ANR：{anr}，耗时 {cost:.1f}s")
        app(text=anr).click()
        time.sleep(3)
        # 点掉 ANR 后系统面板通常才真正出现
        sheet = _any_visible(app, SHEET_TEXTS, timeout=20)

    assert sheet, "LOCATION 页点 Share 后 90 秒内未出现系统分享面板"
    print(f"[观测] 系统分享面板出现耗时 {cost:.1f}s")
    app.screenshot("reports/tc20_share_sheet.png")
    app.press("back")

    # 正常路径不允许出现 ANR：弹框即使被点掉、面板最终出现，也不能算通过，
    # 否则会把 Issue #1 那类主线程阻塞缺陷吞掉。
    assert not anr, (
        f"Status 页分享出现 ANR（{anr}），耗时 {cost:.1f}s；"
        "正常路径不应弹出无响应对话框，见 Issue #1"
    )
