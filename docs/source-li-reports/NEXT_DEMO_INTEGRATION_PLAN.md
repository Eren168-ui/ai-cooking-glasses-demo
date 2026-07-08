# 下一步 Demo 集成计划

目标路线：

```text
SDK 人工核验 -> SDK Test Console -> glasses_sdk_agent -> 厨房 demo
```

## 当前不要做什么

- 不要直接开始完整厨房 demo。
- 不要绕过 SDK 去写裸 ADB/共享内存临时命令。
- 不要把 text event listener 当成 HUD 主动显示。
- 不要在主线时间里修 SPP。SPP 是 classic Bluetooth/RFCOMM，当前卡在系统蓝牙服务，不是 SDK example 编译问题。

## Step 1：恢复设备在线

2026-06-28 初次检查时 ADB 为空；重启 ADB server 后设备已恢复在线：

```text
adb devices -l
1fc596d25120cf7e       device product:osaig_glass model:O1_E device:o1e transport_id:1
```

如果后续又变成空列表，再按下面步骤恢复。

先做：

1. 重新插拔 USB。
2. 换一个 USB 口或数据线。
3. 确认眼镜端 USB 调试/授权弹窗。
4. 再执行：

```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe devices -l
```

看到 `O1_E` 后才能继续实测。

## Step 2：补人工确认

优先补这四项：

| 项 | 成功标准 |
|---|---|
| camera | 打开新拍图片，用户确认是眼镜当前视角 |
| TTS | 用户听到“厨房助手已启动” |
| PCM audio | 用户听到测试音 |
| button/GPIO | 用户按实体键，终端出现 press/release |

这些完成后，表里的对应项从 `PARTIAL` 改成 `READY`。

## Step 3：解决 HUD/display 主动显示

源码和设备排查结果：

- SDK 文档提到 Display Client API。
- 存在 `D:\openglasses\OpenSource-Ai-Glasses\SDK\ai_glass_sdk\include\ai_display.h`。
- 存在 `D:\openglasses\OpenSource-Ai-Glasses\SDK\ai_glass_sdk\docs\Display_Client_API.md`。
- 本地 examples 目录没有 `display_example`。
- 本地 SDK 树未找到 `src\ai_display.c`，需要确认库里是否已经包含实现，或者 SDK 包是否缺源文件。
- 眼镜上存在 `/var/run/ai_display_service`。
- 眼镜上存在 `/oem/usr/bin/display-service` 进程。
- 已新增并编译 `tools\display_probe.c`。
- 已推送并运行 `/userdata/sdk_examples/build/display_probe`，日志显示 `display_probe committed text: AI OK`。

已执行检查：

```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe shell "ls -l /tmp /var/run | grep -i display; ps | grep -i display"
```

已执行测试：

```text
./display_probe "AI OK"
```

成功标准已达到：用户已确认眼镜 HUD 上看到 `AI OK`。HUD/display 可以从 `PARTIAL` 改成 `READY`。

## Step 4：SDK Test Console

先做一个很小的控制台，不追求完整美观：

- 输入框：输入要播报/显示的文字。
- 按钮：TTS。
- 按钮：HUD 显示。
- 按钮：拍照。
- 按钮：等待按键。
- 按钮：录音 6 秒。
- 按钮：HTTP 测试。
- 按钮：WebSocket 测试。
- 日志区：显示每一步命令和结果。
- 图片区：展示刚拉回来的眼镜照片。

控制台的作用是把 SDK 能力串起来，避免每次手敲命令。

## Step 5：封装 glasses_sdk_agent

目标命令：

```bash
./glasses_sdk_agent capture
./glasses_sdk_agent speak "厨房助手已启动"
./glasses_sdk_agent display "AI OK"
./glasses_sdk_agent wait_button
./glasses_sdk_agent record 6
./glasses_sdk_agent status
```

封装原则：

- 只调用 SDK。
- 每个命令都返回清晰状态码和日志。
- 先把单项 SDK 跑稳，再接厨房业务。

## Step 6：接厨房 demo

最小厨房 demo 只做 3 步：

1. 识别食材。
2. 提示准备动作。
3. 提示下锅顺序。

流程：

```text
开始 demo -> 眼镜拍照 -> 电脑/云端识别 -> 生成提示 -> 眼镜 TTS 播报 -> HUD 显示 -> 用户按眼镜按钮 -> 下一步
```

进入这个阶段的门槛：

- camera READY
- TTS READY
- HUD/display READY
- button/GPIO READY
- HTTP 或 WebSocket 至少一个 READY
