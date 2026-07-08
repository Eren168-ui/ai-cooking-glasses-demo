# REAL_AI_GATED_STATE_MACHINE_REPORT

## 1. 当前一句话结论

已把 V1.6 自动步骤推进从 timeline/timer 可直接推进，改为只有 AI 视觉结果满足当前步骤完成条件后才允许推进；时间线现在只作为 hint 记录，不再调用步骤推进。

## 2. 原来的步骤推进逻辑审计

- `demo_backend/server.py` 会读取 `demo_backend/recipe_steps/demo_recipe_steps.json` 里的 `start_sec` / `end_sec`。
- 原逻辑存在 `timeline_target_index(elapsed_seconds)` 和 `maybe_timeline_transition(elapsed_seconds)`。
- 原 `maybe_timeline_transition()` 在时间命中后会调用 `enter_auto_step(next_index, reason="timeline_assisted")`。
- 自动循环 `auto_observe_loop()` 在每轮 capture / AI 分析之前调用该时间线函数。

## 3. 是否发现 timer-only / transcript-only 自动推进

发现 timer/timeline 推进风险：`start_sec` 可触发 `timeline_assisted` 进入下一步。

没有发现 transcript 时间轴直接推进代码；本轮未修改 recipe_steps。

## 4. 本轮修改了什么

- 修改 `demo_backend/server.py`：
  - 增加 `timer_hint_only=true` 配置标记。
  - `maybe_timeline_transition()` 改为只记录 `TIMER_HINT_ONLY` 和 `STEP_DECISION stay`，不再进入下一步。
  - 增加 `log_step_decision()`，`events.jsonl` 中直接写入 `event: STEP_DECISION`。
  - 增加 AI 结果归一化字段：`image_quality`、`possible_step_id`、`matches_current_step`、`current_step_confidence`、`ready_for_next_step`、`evidence`。
  - `maybe_auto_transition()` 改成 AI-gated/no-skip 状态机。
  - capture 失败、AI 失败、AI timeout、低置信度、坏画面、缺少 evidence 都只 stay。
- 修改 `demo_backend/static/index.html`：
  - 在现有 8790 控制台追加 AI analyzing、AI backend、latest capture、AI confidence、decision source、current decision、reason、latest AI result、next step。

## 5. 现在步骤推进条件

必须满足：

- AI vision 已调用且返回成功；
- `image_quality` 不是 `blurry` / `dark` / `blocked` / `unknown`；
- `current_step_confidence >= 0.65`；
- `ready_for_next_step == true`；
- `evidence` 非空；
- 不允许跳过多步；
- 需要连续 2 次 AI 确认才进入下一步。

## 6. AI 视觉后端调用路径

`auto_observe_loop()` -> `request_auto_capture()` -> `analyze_auto_capture_with_aliyun(frame_file)` -> `maybe_auto_transition(result)`。

模型仍使用 DashScope/Qwen-VL 路径：`DASHSCOPE_API_KEY`、`DASHSCOPE_BASE_URL`、`DASHSCOPE_VISION_MODEL`。

## 7. 时间线现在如何使用

`start_sec/end_sec` 只作为 expected window / hint：

- 写入 `AUTO_TIMER_HINT_ONLY`；
- 写入 `STEP_DECISION`，`decision_source=timer_hint_only`，`decision=stay`；
- 不调用 `enter_auto_step()`；
- 不触发 HUD/TTS 播报下一步。

## 8. fallback 现在如何处理

- AI 不可用：记录 `AI_UNAVAILABLE` 或 `AI_TIMEOUT`，并写 `STEP_DECISION stay`。
- capture 不可用：记录 `FRAME_UNAVAILABLE`，并写 `STEP_DECISION stay`。
- manual force next 仍然是人工按钮路径，记录为 manual override，不伪装成 AI。
- 旧的 `/api/confirm_recognition` manual fallback 没有接入自动步骤状态机。

## 9. 控制台显示字段

现有控制台新增：

- 当前步骤；
- 下一步骤；
- AI analyzing；
- AI backend；
- latest capture time；
- latest AI confidence；
- decision source；
- current decision；
- decision reason；
- latest AI result；
- existing events log。

## 10. events.jsonl 证据字段

新增/确认字段：

```json
{
  "event": "STEP_DECISION",
  "step_id": "...",
  "step_index": 0,
  "capture_id": "...",
  "ai_called": true,
  "ai_ok": true,
  "decision_source": "ai_vision",
  "timer_used_as_hint_only": true,
  "image_quality": "clear",
  "detected_actions": [],
  "matched_current_step": true,
  "ready_for_next_step": true,
  "confidence": 0.95,
  "decision": "stay | advance | ask_confirm",
  "reason": "..."
}
```

自测证据目录：

`demo_backend/demo_runs/ai_gated_selftest_20260708_185420/`

关键结果：

- timer elapsed=999 后 step index 仍为 0；
- low confidence 后 step index 仍为 0；
- 第一次高置信 AI 确认后仍 stay；
- 第二次高置信 AI 确认后 step index 从 0 到 1；
- `events.jsonl` 包含 `STEP_DECISION`、`AUTO_TIMER_HINT_ONLY`、`AUTO_STEP_ADVANCE_AI_CONFIRMED`。

## 11. 六项验收测试结果

1. 眼镜不对准视频：未做完整真机复测；后端规则已保证无 AI 视觉确认不推进。
2. 视频暂停：已用 timer elapsed=999 自测证明时间线不推进。
3. 视频继续播放：已用模拟 AI 成功结果证明连续 2 次 AI 确认才推进一步。
4. 错误画面：后端规则会在 `image_quality` bad、mismatch、missing evidence 时 stay。
5. 跳到后面步骤：后端规则会记录 `USER_CONFIRM_REQUIRED`，不自动多步跳转。
6. HUD 中文显示：本轮未改 HUD；当前 8790 `/api/state` 显示 `agent_connected=false`，不能写成本轮真机已复验通过。

## 12. HUD 中文验证结果

本轮没有修改 agentd / launcher / HUD 字体，也没有 adb push。

上一轮已有日志级证据显示 launcher 收到中文：

`[Launcher][BLE] UI updated: 前方有人，请注意。设备已连接，正在识别中！`

但本轮重启 8790 后 `/api/state` 为 `agent_connected=false`，所以本报告只写：HUD 中文未在本轮重新完成现场验收。

## 13. 是否影响 baseline

未覆盖：

- `releases/v1_6_video_demo_working_20260708_001541/`
- `releases/v1_6_video_demo_working_20260708_001541.zip`

新增备份：

`releases/pre_ai_gated_fix_20260708_184712/`

## 14. 仍然存在的问题

- 当前 8790 后端已启动，但 `/api/state` 显示 `agent_connected=false`，需要让眼镜/agent 重新连接后做完整真机验收。
- 控制台 HTML 在 PowerShell 输出中会显示乱码，这是 Windows 控制台解码问题；页面本身带 `<meta charset="utf-8">`。
- 未把所有真实厨房画面跑完 12 步；本轮验证重点是状态机门禁，而非全流程视觉识别质量。

## 15. 下一步建议

1. 让 agent/glasses 重新连到 8790，确认 `/api/state.agent_connected=true`。
2. 用当前控制台跑暂停视频、错误画面、跳步三项真机测试，检查 `events.jsonl` 的 `STEP_DECISION`。
3. 如果 AI 经常 stay，下一轮只调 prompt/criteria，不恢复 timer 自动推进。
