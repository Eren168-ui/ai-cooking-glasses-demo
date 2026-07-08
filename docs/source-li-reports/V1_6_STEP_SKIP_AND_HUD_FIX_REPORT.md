# V1_6_STEP_SKIP_AND_HUD_FIX_REPORT

## 1. 为什么之前 12 步只播 6-7 步

之前自动推进过松：当 AI 从单帧中看到后面步骤画面时，状态机可能把后面画面当成进度依据，导致中间步骤没有逐步进入和播报。视频 demo 又是屏幕视频，不是真实连续做饭，抽帧可能漏掉关键动作，所以只靠视觉完成判断会跳过中间步骤。

## 2. no-skip 顺序推进

现在启用 no-skip：

```text
当前 N
最多自动进入 N+1
看到 N+2 或更后，只记录 VISUAL_LATER_STEP_DETECTED / SKIP_BLOCKED
连续满足条件后也只进入 N+1
低置信度保持 N
看到 N-1 不回退，只记录 POSSIBLE_PREVIOUS_STEP_IGNORED
只有 reset 才回第一步
```

新增事件：

```text
NO_SKIP_MODE_ENABLED
SKIP_BLOCKED
NEXT_STEP_ONLY_TRANSITION
VISUAL_LATER_STEP_DETECTED
LOW_CONFIDENCE_HOLD
POSSIBLE_PREVIOUS_STEP_IGNORED
STEP_DWELL_BLOCKED
```

## 3. timeline assisted mode

已启用：

```text
demo_scene_type = screen_video_demo
transition_mode = timeline_assisted
min_step_dwell_seconds = 3.0
```

`demo_recipe_steps.json` 已补 `start_sec` / `end_sec`。自动 demo 启动后，根据 elapsed seconds 辅助顺序进入步骤。即使时间轴检测到更后步骤，也只允许进入下一步，避免从第 2 步直接跳第 5 步。

## 4. 每步播报保证

每次 `enter_auto_step()` 都会强制发送一次 HUD/TTS，并记录：

```text
spoken_step_ids
unspoken_step_ids
step_entered_events
spoken_steps_count
unspoken_steps_count
```

summary 会写入这些字段，用于检查 12 步是否都播报过。

## 5. 是否引入多 AI API

否。只预留：

```text
transition_verifier_enabled = false
```

当前先用 no-skip + timeline assisted 解决跳步，不引入多模型投票，避免成本和延迟上升。

## 6. HUD ?? 判断原因

检查发现 `glasses_sdk_agentd.c` 在找不到中文字形时会绘制 `?`。本轮不修改 agentd、不补 `zh_font.h`，只在后端做安全短句。

可能原因：

```text
1. 后端发送了字库不支持的中文。
2. zh_font.h 缺少对应 glyph。
3. DISPLAY 文本包含复杂标点或过长。
```

## 7. HUD safe labels

新增：

```text
sanitize_hud_text(step_id, title, fallback)
is_hud_text_safe(text)
HUD_SAFE_LABELS
```

HUD 统一使用 4-10 字安全短句，例如：

```text
准备食材
挑选番茄
番茄分切
切葱花
打鸡蛋
搅拌蛋液
热锅热油
嫩炒鸡蛋
盛出鸡蛋
炒番茄酱
鸡蛋吸汁
番茄出锅
```

TTS 和 HUD 分离：TTS 保留较完整提示，HUD 只发安全短句。

## 8. 是否仍可能需要补 zh_font.h

是。如果后端只发送上述 safe labels 后眼镜仍显示 `??`，高度怀疑 `zh_font.h` 缺少对应中文字形，需要后续补字库并重新交叉编译 agentd。本轮没有改 agentd。

## 9. 自测结果

已通过：

```text
python -m json.tool demo_backend/recipe_steps/demo_recipe_steps.json
python -m py_compile demo_backend/server.py sdk_test_console/app.py
GET /api/auto/state
```

状态检查：

```text
recipe_steps_count = 12
transition_mode = timeline_assisted
min_step_dwell_seconds = 3.0
spoken_steps_count 字段存在
skip_blocked_count 字段存在
last_hud_text / last_tts_text_sent 字段存在
```

no-skip 模拟：

```text
当前第 2 步，AI 检测到第 5 步
第一次：保持第 2 步，skip_blocked_count + 1
第二次：只进入第 3 步，不跳第 5 步
```

## 10. 真机待验收

```text
1. 在 8791 点击开始自动厨房 Demo。
2. 按视频跑一轮，确认 12 步按顺序播报。
3. 确认不会从第 2 步直接跳第 5 步。
4. 确认每步进入时至少播报一次。
5. 确认 HUD 不再出现 ??。
6. 如果仍出现 ??，记录具体 step_id 和 HUD 文案，用于后续补 zh_font.h。
7. 检查 summary 的 spoken_steps_count / unspoken_steps_count。
```

