# android-auto-test

基于 Python + uiautomator2 + pytest 的 Android 应用 UI 自动化测试项目，被测对象为开源 GNSS 工具 **GPSTest**。采用页面对象（Page Object）模式组织，覆盖启动、页面导航、设置项、输入校验、分享等 22 条用例，并保留 HTML 报告、证据截图与 ANR 原始日志。

## 被测对象

| 项目 | 内容 |
|---|---|
| 应用 | GPSTest（[barbeau/gpstest](https://github.com/barbeau/gpstest)） |
| 版本 | 3.10.6（versionCode 24100），google debug 包，源码构建 |
| 包名 | `com.android.gpstest` |
| 运行环境 | Android Emulator Pixel 6 / Android 14 (API 34) / Google APIs x86_64 |

## 项目结构

```
android-auto-test/
├── conftest.py            # device / app 夹具，失败自动截图
├── pytest.ini             # testpaths=tests，-v --tb=short
├── requirements.txt       # uiautomator2 / pytest / pytest-html
├── pages/                 # 页面对象
│   ├── base_page.py       #   公共操作：抽屉导航、GPS 开关、控件树轮询
│   ├── status_page.py     #   Status 页
│   ├── accuracy_page.py   #   Accuracy 页（输入校验、SAVE、提示弹窗）
│   ├── settings_page.py   #   Settings 页（独立 Activity，滚动 + 勾选）
│   └── help_page.py       #   Help 二级菜单
├── tests/                 # 用例（test_tcNN_*，22 条）
├── tools/                 # 控件树侦察脚本（编写 Page Object 时用）
├── docs/
│   ├── test-plan.md       # 测试计划
│   ├── test-cases.md      # 用例表 + 执行记录 + 缺陷清单
│   ├── test-report.md     # 测试报告
│   └── evidence/          # ANR 原始日志
└── reports/               # HTML 报告 + 用例证据截图
```

## 执行阶段

项目按八个阶段推进，各阶段产出均可在仓库内查证。

| 阶段 | 内容 | 本仓库对应产出 |
|---|---|---|
| 0 | 环境搭建：Android Studio、platform-tools、Pixel 6 / API 34 模拟器、Python 测试依赖 | 见下文「环境要求」 |
| 1 | 跑通官方示例：`testing-samples` 的 Espresso BasicSample | 外部工作区 `../testing-samples`，构建产物未入库 |
| 2 | 确定被测对象与可测功能点 | `notes.md` |
| 3 | 测试设计：计划与用例 | `docs/test-plan.md`、`docs/test-cases.md`（22 条） |
| 4 | 手工执行并记录缺陷 | `docs/test-cases.md`「阶段 4 执行记录」、Issue #1–#4 |
| 5 | 自动化：页面对象 + pytest + HTML 报告 | `pages/`、`tests/`、`conftest.py`、`reports/report.html` |
| 6 | 测试报告 | `docs/test-report.md` |
| 7 | 交付：仓库、README 与运行说明 | `README.md`、本仓库 |

## 环境要求

- Python 3.13（实测 3.13.15）
- Android SDK platform-tools（adb 37.0.1）
- 一台 Android 11 以上的模拟器或真机（需带 Google APIs，GPSTest 依赖 Google Play Services 定位）
- 依赖安装：

```bash
pip install -r requirements.txt   # uiautomator2==3.7.1 / pytest==9.2.0 / pytest-html==4.2.0
```

## 如何运行

### 1. 准备设备与应用

```bash
adb devices                       # 应看到 emulator-5554  device
adb uninstall com.android.gpstest # debug 包与 release 签名不同，装前先卸载
adb install -r GPSTest-google-debug.apk
adb shell pm grant com.android.gpstest android.permission.ACCESS_FINE_LOCATION
adb shell pm grant com.android.gpstest android.permission.ACCESS_COARSE_LOCATION
```

### 2. 跑全量用例并生成报告

```bash
python -m pytest --html=reports/report.html --self-contained-html
```

全量 22 条约需 25–30 分钟（GPSTest 主线程偏慢，单条平均 70–80 秒）。报告为单文件，可直接用浏览器打开。

### 3. 跑单条用例

```bash
python -m pytest tests/test_navigation.py -k tc05 -v
```

### 4. 编写新用例前抓控件树

```bash
python tools/dump_ui.py ui_dump.xml    # 打印当前页面所有 resource-id 与文本
```

## 测试结果

- 用例 22 条：P0 8 条 / P1 11 条 / P2 3 条，**全部通过**
- HTML 报告：[`reports/report.html`](reports/report.html)
- 测试报告：[`docs/test-report.md`](docs/test-report.md)
- 用例与执行记录：[`docs/test-cases.md`](docs/test-cases.md)
- 证据截图：`reports/tc*.png`；ANR 原始日志：`docs/evidence/anr-tc20.log`

## 已发现缺陷

| Issue | 标题 | 严重程度 |
|---|---|---|
| [#1](https://github.com/chensizhe123123/android-auto-test/issues/1) | Accuracy 页编辑态点击分享按钮导致应用无响应（主线程阻塞 60s） | 中 |
| [#2](https://github.com/chensizhe123123/android-auto-test/issues/2) | Accuracy 页空值提交提示文案错误：用纬度范围错误回应空输入 | 低 |
| [#3](https://github.com/chensizhe123123/android-auto-test/issues/3) | Coordinate format 设置行不显示当前值，与同组设置项交互不一致 | 低 |
| [#4](https://github.com/chensizhe123123/android-auto-test/issues/4) | Settings 为独立 Activity，进入后无工具栏与全局导航入口 | 低 |

## 说明

- 测试计划中报告目录写作 `report/`，实际实现为 `reports/`，与证据截图共用同一目录；缺陷 Issue 中的截图引用依赖此路径。
- 阶段 1 的官方示例验证（`testing-samples` 的 Espresso BasicSample）在同一工作区的 `../testing-samples` 内完成，构建产物未纳入本仓库。
- 自动化仅覆盖可断言的界面状态；Status 页的数值格式化（度分秒、单位换算）由手工执行验证并留存截图。

## 许可

本仓库代码采用 [MIT License](LICENSE)。被测应用 GPSTest 由 barbeau 维护，采用 Apache-2.0，不在本仓库内分发。
