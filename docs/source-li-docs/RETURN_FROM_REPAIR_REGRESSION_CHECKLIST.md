# RETURN_FROM_REPAIR_REGRESSION_CHECKLIST

## 1. 用途

这份清单用于眼镜返修回来后的第一轮回归测试。

目标不是开发新功能，而是确认原来已经跑通过的主链路是否仍然成立：

```text
眼镜端 glasses_sdk_agentd 常驻
Windows demo_backend 监听 0.0.0.0:8790
WebSocket 连接
真实拍照
WebSocket binary 图片回传
中文 HUD
中文 TTS
实体键一按一步
DEMO_DONE
summary.md
```

## 2. 回归前原则

1. 不先改代码。
2. 不先重编译。
3. 不先 push 覆盖。
4. 不先改按键逻辑。
5. 不先改 WebSocket 协议。
6. 不把历史成功当作本轮成功。
7. 所有结论以本轮真机证据为准。

## 3. 快速结论表

| 项目 | 结果 | 备注 |
| --- | --- | --- |
| 能充电 | 待测 |  |
| 能开机 | 待测 |  |
| Windows 识别 USB | 待测 |  |
| ADB device 正常 | 待测 |  |
| 眼镜连 Wi-Fi | 待测 |  |
| 后端监听 `0.0.0.0:8790` | 待测 |  |
| agentd 存在 | 待测 |  |
| agentd `WS_CONNECTED` | 待测 |  |
| 拔线后仍连接 | 待测 |  |
| capture 成功 | 待测 |  |
| binary 图片回传 | 待测 |  |
| HUD 中文 | 待测 |  |
| TTS 中文 | 待测 |  |
| 实体键 Step 1 -> Step 2 | 待测 |  |
| 实体键 Step 2 -> Step 3 | 待测 |  |
| Step 3 -> `DEMO_DONE` | 待测 |  |
| `summary.md` 生成 | 待测 |  |
| `MANUAL_DEMO_OK` | 待测 | 只能完整成功后填写 |

## 4. 详细回归清单

### 4.1 硬件基本状态

| 步骤 | 通过标准 | 失败处理 |
| --- | --- | --- |
| 充电 | 插电后能稳定充电 | 停止软件测试，继续硬件排查 |
| 开机 | 眼镜能正常启动 | 记录现象，交硬件或固件排查 |
| 线材 | Type-C/USB 线稳定连接 | 换线、换接口 |
| Windows 识别 | Windows 有设备接入迹象 | 检查驱动、接口、电源 |

### 4.2 ADB 基础检查

ADB 只用于安装、首次启动、调试和崩溃后重启。

命令：

```powershell
adb devices -l
```

通过标准：

```text
能看到 device
不是 offline
不是 unauthorized
```

失败处理：

1. 换 USB 线。
2. 换电脑 USB 口。
3. 检查眼镜授权。
4. 检查驱动。
5. 如果仍失败，不进入 agentd 测试。

### 4.3 Wi-Fi 和 Windows 后端

确认眼镜和 Windows 在同一网络。

启动后端：

```powershell
cd C:\Users\Lenovo\Documents\Codex\2026-06-26\li
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

打开页面：

```text
http://127.0.0.1:8790/
```

通过标准：

```text
页面能打开
后端监听 0.0.0.0:8790
```

失败处理：

1. 检查 Python 是否可用。
2. 检查 8790 是否被占用。
3. 检查 Windows 防火墙。
4. 不要临时改成旧端口 `8787` 或 `8788`。

### 4.4 agentd 文件和启动

确认眼镜端文件：

```text
/userdata/glasses_agent/glasses_sdk_agentd
```

如果文件存在，先不要覆盖。

启动：

```powershell
adb shell "nohup /userdata/glasses_agent/glasses_sdk_agentd --server ws://<Windows_IP>:8790/agent > /tmp/glasses_sdk_agentd_kitchen.log 2>&1 &"
```

通过标准：

```text
WS_CONNECTED
Web 控制台显示 agent connected
```

失败处理：

1. 检查 `<Windows_IP>` 是否是局域网 IP。
2. 检查端口是否是 `8790`。
3. 检查眼镜 Wi-Fi。
4. 检查 Windows 防火墙。
5. 检查 agentd 是否有执行权限。

### 4.5 ADB-free 检查

agentd 连接后，正式 Demo 主流程不应每一步依赖 ADB。

可选验证：

```powershell
adb kill-server
```

或拔掉 USB/Type-C。

通过标准：

```text
WebSocket 仍然连接
后续 HUD / TTS / camera / button 仍能由 agentd 完成
```

失败处理：

1. 检查眼镜 Wi-Fi。
2. 检查 agentd 是否因为断线或供电问题退出。
3. 不要把每一步改回 adb shell。

### 4.6 capture 图片回传

在页面点击：

```text
开始真机厨房 Demo
```

通过标准：

```text
收到 CAPTURE_BEGIN
收到 WebSocket binary
收到 CAPTURE_OK
保存 capture_step1.jpg
```

文件位置：

```text
demo_backend/demo_runs/<run_id>/capture_step1.jpg
```

失败处理：

1. 如果只有路径没有 binary，查 agentd binary frame。
2. 如果没有图片，查 camera SDK。
3. 如果图片不是现场画面，不允许验收 OK。

### 4.7 manual_confirm

当前未接入自动视觉识别。

通过标准：

```text
人工看到图片中确有番茄和鸡蛋
点击人工确认识别
vision_mode=manual_confirm
```

禁止写成：

```text
自动识别成功
AI 已判断 OK
```

### 4.8 HUD 中文

通过标准：

```text
用户戴眼镜，亲眼看到中文 HUD
不是一串问号
不是英文替代
```

失败处理：

1. 检查中文字符是否在当前字体表中。
2. 检查 `zh_font.h`。
3. 不要临场改协议。

### 4.9 TTS 中文

通过标准：

```text
用户戴眼镜，亲耳听到中文 TTS
语音内容和当前步骤对应
```

失败处理：

1. 检查眼镜联网。
2. 检查语音服务。
3. 检查 TTS SDK 返回。

### 4.10 实体键

当前实测兜底方案：

```text
/dev/input/event1
KEY_POWER
value=1
```

通过标准：

```text
按一次：Step 1 -> Step 2
再按一次：Step 2 -> Step 3
再按一次：Step 3 -> DEMO_DONE
```

失败处理：

1. 如果无反应，重新确认当前固件 input event 路径。
2. 如果连跳，确认是否只接受 `value=1`。
3. 不要直接重写按键逻辑。

### 4.11 summary.md

成功后应生成：

```text
demo_backend/demo_runs/<run_id>/summary.md
```

通过标准：

```text
real_glasses_capture: True
vision_mode: manual_confirm
hud_seen_by_human: True
tts_heard_by_human: True
physical_button_pressed_by_human: True
adb_used_to_advance_mainflow: False
demo_done_received: True
final_conclusion: MANUAL_DEMO_OK
```

如果任一项不满足：

```text
final_conclusion 只能是 MANUAL_DEMO_PARTIAL
```

## 5. 回归失败时的记录模板

```text
测试时间：
眼镜状态：
Windows IP：
后端端口：
agentd 是否连接：
失败步骤：
页面状态：
events.jsonl 最后一条：
是否使用 ADB 推进主流程：
是否生成图片：
是否生成 summary：
初步判断：
下一步建议：
```

## 6. 本清单的边界

这份清单只用于返修后第一轮回归。

它不包含：

1. SPP。
2. BLE。
3. record audio。
4. 新 APP。
5. 云端视觉 API 正式接入。
6. 大模型微调。
7. UI 美化。
8. 树莓派支线。

这些都不属于第一轮回归优先级。
