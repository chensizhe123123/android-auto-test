"""Accuracy 页对象（通过抽屉导航进入，页面在主 Activity 内）。

实测要点（ui_accuracy.xml）：
1. 三个输入框的 id 带 _text 后缀（ground_truth_lat_text 等，class=EditText）；
   不带后缀的 ground_truth_lat 是包住输入框的 LinearLayout，对其 set_text 无效。
2. 保存成功后页面切换到"精度对比视图"，多出一个 EDIT 按钮，SAVE 按钮消失。
   由于对比结果会持久化，下次进入 Accuracy 页可能直接停在对比视图，
   因此每次导航后都要先 ensure_edit_state() 回到编辑态。
3. 校验失败时弹的是模态 AlertDialog（标题 Invalid location + 一段正文 + OK 按钮）。
   弹框期间控件树里只有弹框本身，SAVE 和输入框全部消失（实测 dump 仅 6191 字符），
   所以"是否保存成功"必须在关闭弹框之后再判断，否则会误判成保存成功。
"""
import time

from .base_page import BasePage, dismiss_anr

PKG = "com.android.gpstest"

FIELDS = {
    "lat": f"{PKG}:id/ground_truth_lat_text",
    "long": f"{PKG}:id/ground_truth_long_text",
    "alt": f"{PKG}:id/ground_truth_alt_text",
}
SAVE = f"{PKG}:id/save"
EDIT_TEXT = "EDIT"
ALERT_TITLE = f"{PKG}:id/alertTitle"
ALERT_MESSAGE = "android:id/message"
ALERT_BUTTON = "android:id/button1"
MESSAGE_BUTTONS = ("OK", "CLOSE", "GOT IT")

# 输入框为空时，text 属性返回的是提示语而不是空串，判断"是否为空"要先滤掉
HINTS = {
    "lat": "Your latitude",
    "long": "Your longitude",
    "alt": "Meters above WGS84 ellipsoid (Optional)",
}


class AccuracyPage(BasePage):
    """Accuracy 页：坐标输入 + 保存校验。"""

    # ---------- 导航 ----------
    def goto(self, timeout=10):
        """从任意页导航到 Accuracy，并确保处于可编辑状态。"""
        super().goto("Accuracy")
        assert self.wait_loaded(timeout), "未进入 Accuracy 页"
        self.ensure_edit_state()
        return self

    def wait_loaded(self, timeout=10):
        """以 SAVE 按钮或 EDIT 按钮出现作为页面就绪标志。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.d(resourceId=SAVE).exists or self.d(text=EDIT_TEXT).exists(timeout=0.5):
                return True
            dismiss_anr(self.d)
            time.sleep(0.5)
        return False

    def ensure_edit_state(self, timeout=8):
        """若停在精度对比视图，点 EDIT 回到编辑态。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.d(text=EDIT_TEXT).exists(timeout=0.5):
                self.d(text=EDIT_TEXT).click()
                time.sleep(1.5)
                continue
            if self.d(resourceId=SAVE).exists:
                return True
            dismiss_anr(self.d)
            time.sleep(0.5)
        return False

    # ---------- 输入 ----------
    def field(self, key):
        if key not in FIELDS:
            raise KeyError(f"未知输入框: {key}（可选 lat / long / alt）")
        return self.d(resourceId=FIELDS[key])

    def set_field(self, key, value):
        """清空后写入指定输入框。"""
        el = self.field(key)
        if not el.exists(timeout=3):
            raise AssertionError(f"Accuracy 页找不到输入框: {key}")
        el.clear_text()
        el.set_text(str(value))
        time.sleep(0.6)
        return self

    def fill(self, lat=None, long=None, alt=None):
        for key, val in (("lat", lat), ("long", long), ("alt", alt)):
            if val is not None:
                self.set_field(key, val)
        return self

    def clear_all(self):
        for key in FIELDS:
            el = self.field(key)
            if el.exists(timeout=2):
                el.clear_text()
        time.sleep(0.5)
        return self

    def field_value(self, key):
        """读取输入框当前文本；为空时返回空串（滤掉占位提示语）。"""
        raw = (self.field(key).info.get("text") or "").strip()
        return "" if raw == HINTS.get(key) else raw

    # ---------- 校验提示框 ----------
    def wait_message(self, timeout=8, interval=0.4):
        """等待校验提示框弹出，返回 (标题, 正文)；没弹返回 None。

        按 id 精确读取，避免把状态栏时钟等页面其它文字误当成标题。
        """
        deadline = time.time() + timeout
        while time.time() < deadline:
            title_el = self.d(resourceId=ALERT_TITLE)
            if title_el.exists(timeout=0.5):
                title = (title_el.info.get("text") or "").strip()
                msg_el = self.d(resourceId=ALERT_MESSAGE)
                body = (msg_el.info.get("text") or "").strip() if msg_el.exists(timeout=0.5) else ""
                return title, body
            time.sleep(interval)
        return None

    def close_message(self, timeout=2):
        """关闭校验提示框，返回被点的按钮文字。"""
        btn = self.d(resourceId=ALERT_BUTTON)
        if btn.exists(timeout=timeout):
            btn.click()
            time.sleep(1)
            return "OK"
        for label in MESSAGE_BUTTONS:
            el = self.d(text=label)
            if el.exists(timeout=0.5):
                el.click()
                time.sleep(1)
                return label
        return None

    # ---------- 提交与状态 ----------
    def tap_save(self):
        btn = self.d(resourceId=SAVE)
        if not btn.exists(timeout=3):
            raise AssertionError("Accuracy 页找不到 SAVE 按钮")
        btn.click()
        time.sleep(1.5)
        return self

    def result_shown(self, timeout=20):
        """保存成功：出现 EDIT 按钮、SAVE 消失。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.d(text=EDIT_TEXT).exists(timeout=0.5):
                return True
            dismiss_anr(self.d)
            time.sleep(0.5)
        return False

    def still_editing(self):
        """仍处于编辑态（未保存成功）。

        必须先关掉校验提示框：弹框期间整个页面节点都不在控件树里。
        """
        self.close_message(timeout=1)
        return self.d(resourceId=SAVE).exists(timeout=3) and \
            not self.d(text=EDIT_TEXT).exists(timeout=0.5)
