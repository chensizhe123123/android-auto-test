"""Help 相关页面对象：抽屉 Help 是二级选择框，About 指向独立 Activity。

实测结论（v3.10.6 / API 34）：
1. 点抽屉 Help 不直接跳页，而是弹一个只有两项的 AlertDialog
   （标题 Help，选项 What's New? / About），点 About 才进入 .ui.HelpActivity。
2. HelpActivity 是独立 Activity，没有抽屉和工具栏，返回只能按 back 回 MainActivity。
3. About 页首屏可见版本号，形如 "v3.10.6 (24100-google)"，可用于校验被测包版本。
"""
import time

from .base_page import BasePage, dismiss_anr

OPTION_WHATS_NEW = "What's New?"
OPTION_ABOUT = "About"
VERSION_PATTERN = r"v\d+\.\d+\.\d+\s*\(\d+-google\)"


class HelpPage(BasePage):
    def open_options(self, timeout=20):
        """从主界面抽屉打开 Help 选择框，等 About 选项出现即认为弹框已就绪。"""
        self.goto("Help")
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.d(text=OPTION_ABOUT).exists(timeout=1):
                return True
            dismiss_anr(self.d)
            time.sleep(0.5)
        return False

    def options(self):
        """返回选择框内的选项文字。"""
        return [t.strip() for t in self.all_texts()
                if t.strip() in (OPTION_WHATS_NEW, OPTION_ABOUT)]

    def open_about(self, timeout=10):
        el = self.d(text=OPTION_ABOUT)
        if not el.exists(timeout=timeout):
            raise AssertionError("Help 选择框中找不到 About 选项")
        el.click()
        time.sleep(2)
        return self

    def wait_loaded(self, timeout=15):
        deadline = time.time() + timeout
        while time.time() < deadline:
            if str(self.d.app_current().get("activity", "")).endswith("HelpActivity"):
                return True
            dismiss_anr(self.d)
            time.sleep(0.5)
        return False

    def version(self, timeout=10):
        """取 About 页版本号文字，取不到返回 None。"""
        return self.poll(VERSION_PATTERN, timeout=timeout)

    def back_to_main(self, timeout=15):
        """按返回键退出 HelpActivity，等到 MainActivity 回到前台。"""
        self.d.press("back")
        time.sleep(1.5)
        deadline = time.time() + timeout
        while time.time() < deadline:
            if str(self.d.app_current().get("activity", "")).endswith("MainActivity"):
                return True
            time.sleep(0.5)
        return False
