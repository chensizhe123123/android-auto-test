# GPSTest 测试用例表

被测版本：3.10.6（google debug 包，源码构建）
环境：Pixel 6 / Android 14 (API 34) 模拟器
设计方法：等价类划分、边界值分析、场景法
执行状态：22 条已全部执行（阶段 4 手工执行 + 阶段 5 自动化回归），结果见"执行结果"列与下方执行记录

| 编号 | 模块 | 用例名 | 前置条件 | 步骤 | 预期结果 | 优先级 | 执行结果 |
|---|---|---|---|---|---|---|---|
| TC-01 | 启动 | 冷启动进入 Status 页 | App 已安装且未运行 | 1. 点击桌面 GPSTest 图标 | 首次安装或清除数据后冷启动进入 Status 页，标题显示 Status，可见 Lat / Long / Alt / # Sats 等标签 | P0 | 通过 |
| TC-02 | 启动 | 启动后 GPS 开关默认状态 | Auto-Start GNSS 为勾选状态 | 1. 冷启动 App | 工具栏右侧 GPS 开关处于开启状态 | P0 | 通过 |
| TC-03 | 开关 | 关闭 GPS 开关 | 已进入 Status 页且开关为开 | 1. 点击工具栏 GPS 开关 | 开关变为关闭状态，Status 页数值停止刷新 | P0 | 通过 |
| TC-04 | 开关 | 重新开启 GPS 开关 | 开关处于关闭状态 | 1. 再次点击 GPS 开关 | 开关恢复开启，数值恢复刷新 | P0 | 通过 |
| TC-05 | 导航 | Status 切换到 Sky | 已进入 Status 页 | 1. 点左上角菜单图标 2. 点击 Sky | 标题变为 Sky，页面出现极坐标天空图与图例 | P0 | 通过 |
| TC-06 | 导航 | Sky 切换到 Map | 当前处于 Sky 页 | 1. 打开菜单 2. 点击 Map | 标题变为 Map，右上角出现定位到当前位置按钮 | P0 | 通过 |
| TC-07 | 导航 | Map 切换到 Accuracy | 当前处于 Map 页 | 1. 打开菜单 2. 点击 Accuracy | 标题变为 Accuracy，页面显示 Measure accuracy 与三个输入框及 SAVE 按钮 | P0 | 通过 |
| TC-08 | 导航 | Accuracy 切换到 Settings | 当前处于 Accuracy 页 | 1. 打开菜单 2. 点击 Settings | 标题变为 Settings，显示 Display / GNSS / Logging and Output 三组设置项（与 Map 相关的 Min. Distance 等项归在 GNSS 组下） | P1 | 通过 |
| TC-09 | 导航 | Settings 切换到 Help | 当前处于 Settings 页 | 1. 打开菜单 2. 点击 Help 3. 点击 About | 点击 Help 先弹出二级选择框（What's New? / About），点 About 后进入 Help 页，页面标题为 Help | P1 | 通过 |
| TC-10 | 导航 | 返回 Status 页 | 当前处于 Help 页 | 1. 打开菜单 2. 点击 Status | 回到 Status 页，Lat / Long 等字段可见 | P0 | 通过 |
| TC-11 | 设置-外观 | 开启深色主题 | 已进入 Settings 页，Use Dark Theme 未勾选 | 1. 勾选 Use Dark Theme | 勾选框变为勾选状态，界面背景变为深色 | P1 | 通过 |
| TC-12 | 设置-外观 | 关闭深色主题 | Use Dark Theme 已勾选 | 1. 取消勾选 Use Dark Theme | 勾选框取消，界面恢复浅色 | P1 | 通过 |
| TC-13 | 设置-显示 | 切换 Keep Screen On | 已进入 Settings 页 | 1. 取消勾选 Keep Screen On 2. 再次勾选 | 勾选状态随点击正确切换并保持 | P1 | 通过 |
| TC-14 | 设置-格式 | 坐标格式改为 DMS | 已进入 Settings 页，Coordinate format 为 Decimal degrees | 1. 点击 Coordinate format 2. 选择 DMS | 返回后 Status 页 Lat / Long 以度分秒格式显示 | P1 | 通过 |
| TC-15 | 设置-单位 | 距离单位改为 Feet | 已进入 Settings 页，距离单位为 Meters | 1. 点击 Preferred distance units 2. 选择 Feet | 返回后 Status 页 Alt 数值旁单位显示为 ft | P1 | 通过 |
| TC-16 | Accuracy-输入校验 | 空值提交 | 已进入 Accuracy 页 | 1. 不填任何输入框 2. 点击 SAVE | 提示必填项不能为空或按钮不可用，不保存数据 | P1 | 通过（伴随缺陷 #2） |
| TC-17 | Accuracy-输入校验 | 非法字符输入 | 已进入 Accuracy 页 | 1. 在 Your latitude 输入 abc 2. 点击 SAVE | 输入被拒绝或提示格式非法，不保存 | P1 | 通过 |
| TC-18 | Accuracy-边界值 | 纬度上边界 90 | 已进入 Accuracy 页 | 1. 纬度输入 90 2. 经度输入 116 3. 点击 SAVE | 接受输入并保存成功 | P1 | 通过 |
| TC-19 | Accuracy-边界值 | 纬度越界 91 | 已进入 Accuracy 页 | 1. 纬度输入 91 2. 点击 SAVE | 提示纬度超出有效范围，不保存 | P1 | 通过 |
| TC-20 | 分享 | Status 页点击分享按钮 | 已进入 Status 页且 GPS 处于开启状态（分享图标仅在 GPS 开启时出现） | 1. 点击工具栏右侧分享图标 2. 在 App 内 Share 弹窗选择 location_share | 弹出 App 内 Share 弹窗（LOCATION / LOG / DEVICE 三个页签），点 location_share 后拉起系统分享面板 | P2 | 通过 |
| TC-21 | 设置-GNSS | 关闭自启动后重启 | Auto-Start GNSS 已勾选 | 1. 取消勾选 Auto-Start GNSS 2. 结束进程并重新启动 | 启动后 GPS 开关为关闭状态 | P2 | 通过 |
| TC-22 | 启动 | 冷启动恢复上次所在页面 | 曾使用过 App 且停留在非 Status 页面 | 1. 切到 Accuracy 页 2. 执行 am force-stop com.android.gpstest 3. 用 monkey 重新启动 | 回到上次停留的 Accuracy 页面（产品行为，非缺陷） | P2 | 通过（观察项） |

---

## 阶段 4 执行记录（手工执行）

- 执行日期：2026-11-26
- 执行环境：Android Emulator Pixel 6 / Android 14 (API 34) / Google APIs x86_64
- 被测版本：GPSTest 3.10.6 (versionCode 24100)，google debug 包（源码构建）
- 执行结果：22 条全部执行，21 条通过、0 条失败、1 条通过但伴随缺陷（TC-16）

### 逐条结果

| 用例 | 优先级 | 结果 | 说明 |
|---|---|---|---|
| TC-01 | P0 | 通过 | 清除数据后冷启动进入 Status 页；未清数据时恢复上次页面，见 TC-22 |
| TC-02 | P0 | 通过 | GPS 开关默认开启，数值正常刷新 |
| TC-03 | P0 | 通过 | 关闭开关后各项数值冻结不再更新 |
| TC-04 | P0 | 通过 | 重新开启后数值恢复，卫星数为 0/6/6 |
| TC-05 | P0 | 通过 | Status → Sky 切换正常（卫星点缺失属范围外） |
| TC-06 | P0 | 通过 | Sky → Map 切换正常（底图空白属范围外） |
| TC-07 | P0 | 通过 | Map → Accuracy 切换正常 |
| TC-08 | P1 | 通过 | Accuracy → Settings，三组为 Display / GNSS / Logging and Output；Settings 为独立 Activity，无顶部工具栏 |
| TC-09 | P1 | 通过 | 抽屉 Help 弹出二级选择框（What's New? / About），About 进入帮助页，版本号 v3.10.6 (24100-google) 与构建一致 |
| TC-10 | P0 | 通过 | 由 Help 返回 Status，各字段正常显示 |
| TC-11 | P1 | 通过 | 勾选 Use Dark Theme 立即切换深色 |
| TC-12 | P1 | 通过 | 取消勾选恢复浅色 |
| TC-13 | P1 | 通过 | Keep Screen On 勾选状态可切换（真实常亮效果未验证） |
| TC-14 | P1 | 通过 | 坐标格式改为 Degrees, Minutes, Decimal Seconds 后 Status 显示 N 37 25' 19.19"，换算正确 |
| TC-15 | P1 | 通过 | 距离单位改为 Feet 后 Status 显示 16.4 ft，5.0 m → 16.4 ft 换算正确 |
| TC-16 | P1 | 通过（伴随缺陷） | 空值提交被拦截，未保存；但提示文案为纬度范围错误（`between -90 and 90`），未说明必填，见 Issue #2 |
| TC-17 | P1 | 通过 | 纬度输入字母被数字键盘阻止，无法输入非法字符 |
| TC-18 | P1 | 通过 | 纬度 90 / 经度 116 保存成功，出现精度对比视图与 EDIT 按钮；误差巨大因真值与模拟器位置相距过远属预期 |
| TC-19 | P1 | 通过 | 纬度 91 被拦截，停留编辑态且输入值保留 |
| TC-20 | P2 | 通过 | Status 页分享为两级入口：工具栏分享（约 36 秒）→ App 内 Share 弹窗 → location_share → 系统面板（约 11.6 秒）；本路径未出现 ANR |
| TC-21 | P2 | 通过 | 取消 Auto-Start GNSS 后重启，GNSS 不自动开启；再次进入 Settings 该选项仍未勾选（设置持久化正常） |
| TC-22 | P2 | 通过（观察项） | 冷启动恢复上次所在页面（Accuracy），属产品设计行为，非缺陷 |

### 自动化对应关系

22 条用例与 `tests/` 下 22 个测试函数一一对应（`test_tcNN_*`）。其中 TC-14 / TC-15 的"数值格式化呈现"依赖 Status 页自定义绘制的 Canvas 文本，自动化只能断言设置项状态与页面跳转，数值换算由手工执行验证并有截图取证。

### 缺陷清单

| 编号 | 来源 | 类型 | 严重程度 | 状态 |
|---|---|---|---|---|
| #1 | 探索性执行（Accuracy 页编辑态点击分享） | ANR / 主线程阻塞 | 中 | 已提交 https://github.com/chensizhe123123/android-auto-test/issues/1 |
| #2 | TC-16 | 提示文案错误（空值用纬度范围回应） | 低 | 已提交 https://github.com/chensizhe123123/android-auto-test/issues/2 |
| #3 | TC-14 | 交互一致性（设置行不显示当前值） | 低 | 已提交 https://github.com/chensizhe123123/android-auto-test/issues/3 |
| #4 | TC-08 | 信息架构（Settings 无工具栏与导航入口） | 低 | 已提交 https://github.com/chensizhe123123/android-auto-test/issues/4 |

> 注：Issue #1 的复现路径（Accuracy 页编辑态 + 键盘刚收起后点分享）不在 TC-20 的步骤范围内，属阶段 4 执行 TC-20 时的探索性测试发现，因此无独立用例编号；证据见 `docs/evidence/anr-tc20.log`。

### 可用性观察项（均已登记为 Issue）

1. Settings 页为独立 Activity，无顶部工具栏，无法在页内切换页面，只能按返回键退出 → Issue #4
2. Settings 中 Coordinate format 一行不显示当前选中值，需进弹窗查看 radio 才知当前格式 → Issue #3
3. 同类设置项不一致：Auto-Start GNSS、Coordinate format 均不显示当前值，而距离单位一行会显示当前值 → 并入 Issue #3
4. Accuracy 空值提交的提示文案为范围错误（between -90 and 90），未明确说明必填 → Issue #2
