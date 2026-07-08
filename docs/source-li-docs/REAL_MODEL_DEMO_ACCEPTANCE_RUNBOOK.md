# REAL_MODEL_DEMO_ACCEPTANCE_RUNBOOK

## 1. Demo 目标

本轮验证的是：眼镜看到真实画面后，Windows 8790 后端调用阿里云 Qwen-VL 视觉模型识别，再把结果通过眼镜端 agentd 反馈到眼镜 HUD / TTS，并用实体键推进到 DEMO_DONE。

这不是完整真实厨房做菜验收。若使用电脑或平板播放做菜视频，只能记录为“戴眼镜看视频的硬件交互测试”。

## 2. 开始前检查

1. Windows、眼镜连接同一个手机热点。
2. Windows 后端 8790 正在监听 `0.0.0.0:8790`。
3. 8791 控制台打开：`http://127.0.0.1:8791/`。
4. 眼镜 agentd 已连接 8790，8790 `/api/state` 里 `agent_connected=true`。
5. 眼镜摄像头对准真实食材，或对准全屏播放的第一人称做菜视频。
6. 画面里必须清楚出现番茄和鸡蛋，否则模型会拒绝进入演示流程。

## 3. 验收流程

### Step A: 启动真机测试

在 8791 页面点击“开始视频真机测试”。

通过标准：

- 8790 进入 `CAPTURING`。
- 眼镜真实拍照。
- 8790 保存 `capture_step1.jpg`。
- 8790 进入 `RECOGNITION_PENDING`。

失败处理：

- 如果 `agent not connected`，先重新启动 agentd。
- 如果没有图片，检查眼镜 camera / agentd 日志。

### Step B: 调用真实视觉模型

在 8791 页面点击“确认这一步完成”。

通过标准：

- 8790 调用阿里云视觉模型。
- `vision_mode=aliyun_qwen_vl`。
- `vision_model=qwen3-vl-plus` 或当前环境变量指定模型。
- `objects` 至少包含 `番茄` 和 `鸡蛋`。
- 8790 发出 `DISPLAY` 和 `SPEAK` 命令。

失败处理：

- 如果模型说没看到番茄/鸡蛋，重新调整眼镜画面后重跑。
- 如果提示缺少 `DASHSCOPE_API_KEY`，重新用环境变量启动 8790。
- 如果 API 返回错误，只能记录为模型接口失败，不能继续冒充成功。

### Step C: 人工确认 HUD

佩戴者看眼镜屏幕。

通过标准：

- 眼镜上真实显示中文 HUD。
- 不是 8791 网页显示。
- 不是 8790 日志显示。

记录方式：

- 在 8790 后端或 8791 证据区标记 HUD 已显示。

### Step D: 人工确认 TTS

佩戴者听眼镜播报。

通过标准：

- 声音从眼镜端播报。
- 中文内容与当前步骤一致。
- 不是电脑扬声器或浏览器发声。

记录方式：

- 在 8790 后端或 8791 证据区标记 TTS 已播报。

### Step E: 实体键推进

佩戴者按眼镜实体键一次。

通过标准：

- 8790 events 出现 `BUTTON_OK`。
- 流程推进到下一步。
- 一次按键只推进一步。

失败处理：

- 如果无反应，检查 `/dev/input/event1` button 路径和 agentd 日志。
- 如果连跳，记录为实体键防抖问题，不能判通过。

### Step F: 完成三步流程

重复 HUD / TTS / 实体键，直到第三步结束。

通过标准：

- 第 1 步 HUD/TTS 正常。
- 第 1 次实体键推进正常。
- 第 2 步 HUD/TTS 正常。
- 第 2 次实体键推进正常。
- 第 3 步 HUD/TTS 正常。
- 第 3 次实体键推进正常。
- 8790 events 出现 `DEMO_DONE`。

### Step G: 保存 summary

只有以下全部为真，才能保存为通过：

- 眼镜真实图片回传成功。
- 阿里云视觉模型识别成功。
- HUD 由人眼确认在眼镜上显示。
- TTS 由人耳确认从眼镜播报。
- 实体键真实参与推进。
- 8790 收到 `DEMO_DONE`。
- demo 主流程没有每一步依赖 `adb shell`。

最终结论：

- 真实厨房做菜未验收时，不写真实厨房成功。
- 若只是戴眼镜看做菜视频，可写“硬件交互链路通过，但不等于真实厨房做菜验收”。

## 4. 不能算通过的情况

- 只在网页看到结果。
- 只在 8790 日志里看到结果。
- 只用本地图片或视频文件直接喂模型。
- 眼镜没有真实拍照。
- HUD/TTS 没有人佩戴眼镜确认。
- 实体键没有真实参与。
- 用 ADB 每一步推进 speak/display/wait_button。

## 5. 最短复测命令

```powershell
Invoke-RestMethod http://127.0.0.1:8790/api/state
Invoke-RestMethod -Method Post http://127.0.0.1:8790/api/start
Invoke-RestMethod -Method Post http://127.0.0.1:8790/api/confirm_recognition -ContentType application/json -Body '{}'
```

注意：`confirm_recognition` 默认调用阿里云视觉模型。只有调试时显式传 `{"force_manual": true}` 才会走人工兜底。
