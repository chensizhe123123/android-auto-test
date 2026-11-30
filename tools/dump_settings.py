"""侦察：进入 Settings 页，导出并打印 id / 可点击与可勾选控件。"""
import re
import time
import xml.etree.ElementTree as ET

import uiautomator2 as u2

from pages.base_page import BasePage, dismiss_dialogs

d = u2.connect()
d.app_start("com.android.gpstest", stop=True)
time.sleep(4)
dismiss_dialogs(d, rounds=1)

base = BasePage(d)
base.goto("Settings")
time.sleep(2)
print("activity:", d.app_current()["activity"])

xml = d.dump_hierarchy()
with open("ui_settings.xml", "w", encoding="utf-8") as f:
    f.write(xml)

print("\n[id 清单]")
for i in sorted(set(re.findall(r'resource-id="(com\.android\.gpstest[^"]*)"', xml))):
    print("   ", i.split("/")[-1])

print("\n[可点击/可勾选控件]")
root = ET.fromstring(xml)
for n in root.iter("node"):
    cls = (n.get("class") or "").split(".")[-1]
    txt = (n.get("text") or "")[:45]
    rid = (n.get("resource-id") or "").split("/")[-1]
    if n.get("clickable") == "true" or cls in ("Switch", "CheckBox", "CheckedTextView"):
        print(f"   class={cls:<16} id={rid:<20} checkable={n.get('checkable')} "
              f"checked={n.get('checked')} text={txt!r} bounds={n.get('bounds')}")
