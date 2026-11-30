"""调试：坐标格式弹窗结构 + 选 DMS 后 Status 页真实文本。"""
import time

import uiautomator2 as u2

from pages.base_page import BasePage, dismiss_dialogs
from pages.settings_page import SettingsPage

d = u2.connect()
d.app_start("com.android.gpstest", stop=True)
time.sleep(4)
dismiss_dialogs(d, rounds=1)

base = BasePage(d)
base.goto("Settings")
page = SettingsPage(d)
print("Settings loaded:", page.wait_loaded())
page.click_row("Coordinate format")
time.sleep(1)

print("\n[dialog 内容]")
for n in page.nodes():
    t = (n.get("text") or "").strip()
    c = (n.get("class") or "").split(".")[-1]
    if t or c in ("RadioButton", "Button"):
        print(f"   class={c:<14} checked={n.get('checked'):<5} clickable={n.get('clickable'):<5} text={t!r}")

print("\n[点击 DMS 选项]")
el = d(text="Degrees, Minutes, Decimal Seconds")
print("   exists:", el.exists(timeout=3))
el.click()
time.sleep(1.5)
d.press("back")
base.goto("Status")
time.sleep(2)

print("\n[Status 页经纬度相关文本]")
for t in base.all_texts():
    if any(k in t for k in ("Lat", "Long", "N ", "S ", "°")):
        print("   ", repr(t))
