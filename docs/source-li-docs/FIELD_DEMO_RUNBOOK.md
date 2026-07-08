# FIELD_DEMO_RUNBOOK

## 1. 用途

这份 Runbook 用于眼镜返修回来后，重新跑“真机厨房最小闭环 Demo”。

当前眼镜不可用期间不要执行这里的真机步骤。本文档只记录现场操作顺序，避免后续临场忘记端口、地址、验收条件。

## 2. 当前主线结论

当前主线是：

```text
Windows demo_backend
  <--- WebSocket --->
眼镜端 glasses_sdk_agentd
  ---> 调用官方 SDK: camera / HUD / TTS / button
```

正式后端端口：

```text
0.0.0.0:8790
```

眼镜端 agentd 连接地址格式：

```text
ws://<Windows_IP>:8790/agent
```

识别模式：

```text
vision_mode=manual_confirm
```

这表示目前是人工确认识别，不是自动视觉模型识别。

## 3. 不能混淆的历史端口

以下端口出现在早期 V2 验收或临时脚本里：

```text
8787
8788
```

当前现场 Demo 主入口不要使用这些旧端口。当前应使用：

```text
8790
```

## 4. 现场准备

### 4.1 硬件

确认：

1. 眼镜能充电。
2. 眼镜能开机。
3. USB/Type-C 线能被 Windows 识别。
4. 眼镜能连上和 Windows 同一网络的 Wi-Fi。
5. 眼镜电量足够完成一轮 Demo。

如果充电、开机或 USB 识别失败，不进入软件流程。

### 4.2 Windows

确认当前工程目录：

```powershell
cd C:\Users\Lenovo\Documents\Codex\2026-06-26\li
```

启动后端：

```powershell
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

打开控制台：

```text
http://127.0.0.1:8790/
```

确认 Windows 当前 Wi-Fi IP。agentd 启动时需要用这个 IP，而不是 `127.0.0.1`。

## 5. 首次启动 agentd

ADB 只允许用于安装、首次启动、调试日志和崩溃后重启。

确认设备：

```powershell
adb devices -l
```

通过标准：

```text
能看到 device
不是 offline
不是 unauthorized
```

启动 agentd：

```powershell
adb shell "nohup /userdata/glasses_agent/glasses_sdk_agentd --server ws://<Windows_IP>:8790/agent > /tmp/glasses_sdk_agentd_kitchen.log 2>&1 &"
```

后端或日志应看到：

```text
WS_CONNECTED
```

如果没有连接，先检查：

1. Windows 后端是否监听 `0.0.0.0:8790`。
2. Windows 防火墙是否拦截。
3. 眼镜和 Windows 是否在同一 Wi-Fi。
4. agentd 启动地址里的 `<Windows_IP>` 是否正确。

## 6. ADB-free 验收原则

agentd 首次启动后，正式 Demo 主流程不应再靠每一步 `adb shell` 推进。

ADB 不应作为：

```text
speak
display
capture
wait_button
Demo 主流程推进
```

现场演示前可以拔掉 USB/Type-C，以证明 Demo 主流程不是靠 ADB 每步调用。

## 7. 真机厨房 Demo 操作流程

### 7.1 开始 Demo

在 Web 控制台点击：

```text
开始真机厨房 Demo
```

预期：

1. 眼镜执行真实拍照。
2. 图片通过 WebSocket binary 回传。
3. 后端保存：

```text
demo_backend/demo_runs/<run_id>/capture_step1.jpg
```

4. 页面进入：

```text
RECOGNITION_PENDING
```

### 7.2 人工确认识别

确认图片确实来自眼镜真实拍摄。

如果图片能看到真实食材，点击：

```text
人工确认识别：番茄 + 鸡蛋
```

此时后端应记录：

```text
vision_mode=manual_confirm
objects=["番茄","鸡蛋"]
```

注意：这不是自动识别成功。

### 7.3 HUD / TTS / 实体键三步流程

用户戴眼镜确认：

1. HUD 显示中文。
2. TTS 播报中文。
3. 每一步完成后，按一次眼镜左侧实体键。

按键预期：

```text
Step 1 -> Step 2
Step 2 -> Step 3
Step 3 -> DEMO_DONE
```

按键要求：

1. 每按一次只推进一步。
2. 不能连跳。
3. 不能无反应。

当前按键兜底方案是：

```text
/dev/input/event1
KEY_POWER
value=1
```

不要随意改这段逻辑。

## 8. 人工验收勾选

Demo 到 `DEMO_DONE` 后，在 Web 控制台勾选：

```text
我戴着眼镜看到了 HUD
我戴着眼镜听到了 TTS
我按了实体键且流程进入下一步
图片来自眼镜真实拍摄
demo 主流程没有使用 adb shell
```

然后点击：

```text
写入人工验收结论
```

只有全部条件满足，且收到 `DEMO_DONE`，才可以写：

```text
MANUAL_DEMO_OK
```

否则只能写：

```text
MANUAL_DEMO_PARTIAL
```

## 9. 成功证据

一轮有效 Demo 至少应留下：

```text
demo_backend/demo_runs/<run_id>/capture_step1.jpg
demo_backend/demo_runs/<run_id>/events.jsonl
demo_backend/demo_runs/<run_id>/run.log
demo_backend/demo_runs/<run_id>/summary.md
```

`summary.md` 中应确认：

```text
vision_mode: manual_confirm
real_glasses_capture: True
hud_seen_by_human: True
tts_heard_by_human: True
physical_button_pressed_by_human: True
adb_used_to_advance_mainflow: False
demo_done_received: True
final_conclusion: MANUAL_DEMO_OK
```

## 10. 失败时优先看什么

| 现象 | 优先检查 |
| --- | --- |
| 页面显示 agent not connected | agentd 是否启动、Windows IP 是否正确、8790 是否开放 |
| 无图片 | camera 是否成功、是否收到 binary frame、后端是否保存 |
| 图片不是眼镜拍的 | 不要验收 OK，重新拍 |
| HUD 乱码或问号 | 中文字体渲染、`zh_font.h`、显示文本 |
| TTS 无声音 | 眼镜联网、语音服务、TTS SDK |
| 按键无反应 | `/dev/input/event1` 是否仍是当前设备按键 |
| 按一次跳多步 | 是否只认 `KEY_POWER value=1` |
| 拔线后断 | agentd 是否仍在运行、Wi-Fi 是否稳定 |

## 11. 明确禁止

现场回归前不要做：

1. 重写 agentd。
2. 改 WebSocket 协议。
3. 改 `/dev/input/event1` 按键逻辑。
4. 改 `demo_backend/server.py` 状态机。
5. 把 `manual_confirm` 写成自动识别。
6. 用 mock demo 替代真机 demo。
7. 把历史 `MANUAL_DEMO_OK` 当成返修后的新验收结果。
