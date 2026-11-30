"""Settings 页对象（独立 Activity: .ui.Preferences）。

页面是 AndroidX Preference 列表：每行 = 可点击 LinearLayout + 标题 TextView
+ 右侧 CheckBox（全部同名 checkbox，无独立 id）。
因此按"标题文字 + 同行 y 坐标"定位对应的 CheckBox。
"""
import re
import time
import xml.etree.ElementTree as ET

from .base_page import BasePage, dismiss_anr

CHECKBOX_CLASS = "android.widget.CheckBox"


class SettingsPage(BasePage):
    ACTIVITY_SUFFIX = ".ui.Preferences"

    def wait_loaded(self, timeout=10):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if str(self.d.app_current().get("activity", "")).endswith("Preferences"):
                return True
            time.sleep(0.5)
        return False

    def nodes(self):
        return list(ET.fromstring(self.d.dump_hierarchy()).iter("node"))

    @staticmethod
    def _rect(node):
        b = re.findall(r"\d+", node.get("bounds") or "")
        return tuple(int(v) for v in b) if len(b) == 4 else None

    def scroll_to(self, title, max_swipes=8):
        """上滑直到指定标题文字出现。"""
        for _ in range(max_swipes):
            for n in self.nodes():
                if (n.get("text") or "").strip() == title:
                    return True
            self.d.swipe(540, 1800, 540, 800, 0.3)
            time.sleep(1)
        return False

    def checkbox_at(self, title):
        """找与标题文字同一行的 CheckBox 节点。"""
        nodes = self.nodes()
        rows = [n for n in nodes if (n.get("text") or "").strip() == title]
        if not rows:
            return None
        row = self._rect(rows[0])
        if row is None:
            return None
        y_center = (row[1] + row[3]) // 2
        best, best_delta = None, 10 ** 9
        for n in nodes:
            if n.get("class") != CHECKBOX_CLASS:
                continue
            r = self._rect(n)
            if r is None:
                continue
            delta = abs((r[1] + r[3]) // 2 - y_center)
            if delta < best_delta:
                best, best_delta = n, delta
        return best

    def open_dialog(self, title, option_text, timeout=24):
        """点击设置行并等待弹窗内出现指定选项；被 ANR 弹窗遮挡时自动重试。"""
        for _ in range(3):
            self.click_row(title)
            if self.wait_text(option_text, timeout=timeout // 3):
                return True
            dismiss_anr(self.d)
        return False

    def click_row(self, title):
        """点击设置项所在行（用于打开弹窗类设置：坐标格式 / 距离单位）。"""
        self.scroll_to(title)
        for n in self.nodes():
            if (n.get("text") or "").strip() == title:
                self.tap_node(n)
                time.sleep(1.5)
                return self
        raise AssertionError(f"Settings 中找不到行: {title}")

    def option_checked(self, text):
        """弹窗里某个选项是否处于选中状态（用于单选组）。"""
        for n in self.nodes():
            if (n.get("text") or "").strip() == text:
                return n.get("checked") == "true"
        return False

    def is_checked(self, title):
        # 设置项可能在首屏之外，先滚动到它所在位置再读勾选状态
        self.scroll_to(title)
        cb = self.checkbox_at(title)
        if cb is None:
            raise AssertionError(f"未找到设置项或其勾选框: {title}")
        return cb.get("checked") == "true"

    def set_checked(self, title, want=True):
        self.scroll_to(title)
        if self.is_checked(title) != want:
            self.tap_node(self.checkbox_at(title))
            time.sleep(1.5)
        return self
