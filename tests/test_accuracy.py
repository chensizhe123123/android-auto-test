"""Accuracy 用例（TC-16 / TC-17 / TC-18 / TC-19）。

实测结论（本轮运行补充）：校验失败时 GPSTest 弹模态 AlertDialog，
标题 Invalid location、按钮 OK，弹框期间页面节点全部不在控件树里。
因此所有"是否保存成功"的判断都必须在 wait_message()/still_editing() 里
先关掉弹框，否则会误判成保存成功（首轮 3 条失败即此原因）。

断言原则（见 docs/test-plan.md 第 4 节）：只断言稳定可观测的结果。
- 硬断言：弹框是否出现、是否进入结果视图、输入值是否保留
- 软观测：弹框正文用 print 留痕；正文文案是否正确按可用性观察项记录，
  不做硬断言，避免把已知缺陷固化成"预期行为"
"""
from uiautomator2 import Device

from pages.accuracy_page import AccuracyPage


def test_tc16_empty_submit(app: Device):
    """TC-16：三个输入框全空时点 SAVE，应被拦截，不进入结果视图。"""
    page = AccuracyPage(app).goto()
    page.clear_all()
    page.tap_save()

    msg = page.wait_message(timeout=8)
    app.screenshot("reports/tc16_empty_submit.png")   # 截图留证：弹框内容
    print(f"[观测] 空值提交提示: {msg!r}")

    assert msg is not None, "空值提交没有任何提示"
    assert msg[0] == "Invalid location", f"提示标题与预期不符: {msg[0]!r}"
    assert page.still_editing(), "空值提交竟然保存成功，进入了结果视图"
    assert page.field_value("lat") == "", "空值提交后纬度框被写入了内容"


def test_tc17_illegal_chars(app: Device):
    """TC-17：纬度输入非数字，保存应被拦截。

    说明：手工执行时数字键盘直接阻止了字母输入；自动化走 ACTION_SET_TEXT
    绕过键盘，因此这里断言的重心是"能否被保存"，而不是"能否输入"。
    """
    page = AccuracyPage(app).goto()
    page.clear_all()
    page.set_field("lat", "abc")
    typed = page.field_value("lat")
    page.tap_save()

    msg = page.wait_message(timeout=6)
    app.screenshot("reports/tc17_illegal_chars.png")
    print(f"[观测] 纬度框实际内容: {typed!r}，提交提示: {msg!r}")

    assert page.still_editing(), "非法字符被保存成功，进入了结果视图"


def test_tc18_boundary_lat_90(app: Device):
    """TC-18：纬度上边界 90 + 经度 116，应保存成功并进入对比视图。"""
    page = AccuracyPage(app).goto()
    page.fill(lat=90, long=116)
    page.tap_save()

    assert page.result_shown(timeout=20), "合法边界值 90 / 116 未能保存"
    app.screenshot("reports/tc18_lat_90_saved.png")


def test_tc19_out_of_range_lat_91(app: Device):
    """TC-19：纬度越界 91，应被拦截，且输入值保留在输入框内。"""
    page = AccuracyPage(app).goto()   # 内部会先退出上一次的对比视图
    page.fill(lat=91, long=116)
    page.tap_save()

    msg = page.wait_message(timeout=8)
    app.screenshot("reports/tc19_lat_91_rejected.png")
    print(f"[观测] 越界提交提示: {msg!r}")

    assert msg is not None, "越界提交没有任何提示"
    assert msg[0] == "Invalid location", f"提示标题与预期不符: {msg[0]!r}"
    assert "between -90 and 90" in msg[1], f"越界提示未说明有效范围: {msg[1]!r}"
    assert page.still_editing(), "越界值 91 被保存成功"
    kept = page.field_value("lat")
    assert kept.startswith("91"), f"越界值未被保留，输入框内容为 {kept!r}"
