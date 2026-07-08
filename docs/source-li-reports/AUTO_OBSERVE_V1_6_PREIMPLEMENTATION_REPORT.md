# AUTO_OBSERVE_V1_6_PREIMPLEMENTATION_REPORT

## 1. 当前一句话结论

当前 8790 后端已经具备真机 WebSocket agent、单次 capture 回传、千问视觉单次识别、HUD/TTS、WAIT_BUTTON、DEMO_DONE 和 summary 保存能力；但它现在仍是“点一次、拍一次、识别一次、播报一次、等按键”的测试工具形态，没有 V1.6 需要的自动观察循环、画面变化检测、连续步骤状态机和自动/半自动步骤推进。

V1.6 建议先只改 8790 后端和 Web 控制台，不改 agentd、不进虚拟机、不交叉编译。实体键在 V1.6 里只能低风险地作为 WAIT_BUTTON 后的人工纠错/强制下一步，真正常驻监听单击/双击/长按应放到 V2。

## 2. 本轮扫描了哪些文件

本轮没有递归全仓库深扫。当前新线程目录 `C:\Users\Lenovo\Documents\Codex\2026-07-07\ni-h` 只有 `work/` 和 `outputs/`，未找到项目代码；随后用有限目录定位到最像当前真实项目的目录：

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li
```

实际读取/检查：

| 路径 | 结果 |
| --- | --- |
| `demo_backend/README.md` | 已读，确认 8790 启动方式和当前手动流程 |
| `demo_backend/server.py` | 已读，确认后端入口、API、WebSocket、capture、千问、HUD/TTS、WAIT_BUTTON、DEMO_DONE、summary |
| `demo_backend/static/index.html` | 已读，确认 Web 控制台按钮 |
| `demo_backend/demo_runs/20260707_175948/summary.md` | 已读最近运行摘要之一 |
| `demo_backend/demo_runs/20260707_175948/events.jsonl` | 已读最近运行事件尾部 |
| `reports/SCREEN_VIDEO_DEMO_UX_OPTIMIZATION_REPORT.md` | 已读，作为 screen_video_test 现状旁证 |
| `reports/*.md` / `docs/*.md` 关键词 | 有限关键词检索 |
| `work/glasses_sdk_agentd/README.md` | 已读，确认 agentd 命令协议 |
| `work/glasses_sdk_agentd/glasses_sdk_agentd.c` | 只读入口和关键函数片段，未改 |

未找到：

| 项 | 结果 |
| --- | --- |
| 独立 `screen_video_test/` 目录 | 未找到 |
| 独立 `qwen/`、`vision/`、`image_analyze/` 文件或目录 | 未找到 |
| 除 `server.py` 内嵌千问调用外的视觉模块 | 未找到 |

注意：当前 `server.py` 和 `index.html` 中有明显中文编码乱码，但代码结构仍可识别。本报告不修改源码。

## 3. 当前 8790 后端真实结构

| 问题 | 当前真实情况 | 文件位置 |
| --- | --- | --- |
| 后端入口文件 | aiohttp 单文件后端 | `demo_backend/server.py` |
| 端口 | 默认 `0.0.0.0:8790`，命令行 `--port` 可覆盖 | `server.py` 末尾 `argparse` |
| WebSocket agent 入口 | `GET /agent`，agent 连入后保存到全局 `AGENT_WS` | `ws_agent()` / `create_app()` |
| API 列表 | `GET /`, `GET /agent`, `GET /api/state`, `POST /api/start`, `POST /api/confirm_recognition`, `POST /api/checks`, `POST /api/finalize`, `POST /api/tts`, `GET /api/capture`, 静态 `/demo_runs/` 和 `/static/` | `create_app()` |
| capture 命令 | `/api/start` 发送 `{"type":"START_KITCHEN_DEMO"}`；agentd 端把 `START_KITCHEN_DEMO` 和 `CAPTURE` 都当作一次 SDK capture；图片通过 WebSocket binary 回传 | `start_demo()`、`ws_agent()`；agentd `handle_message()` |
| 图片保存 | 当前每个 run 保存为 `demo_runs/<run_id>/capture_step1.jpg`；不是多帧 buffer | `ws_agent()` 的 `CAPTURE_OK` 处理 |
| display / HUD 命令 | `send_agent({"type":"DISPLAY","text":...})`，等待 `DISPLAY_OK` 后进入 SPEAK | `start_step()`、`start_screen_video_feedback()`、`advance_after_agent()` |
| speak / TTS 命令 | `send_agent({"type":"SPEAK","text":...})`，等待 `SPEAK_OK` 后进入 WAIT_BUTTON；另有 `/api/tts` 手动发送 TTS | `advance_after_agent()`、`tts_api()` |
| wait_button 命令 | SPEAK_OK 后发送 `{"type":"WAIT_BUTTON"}`，agentd 阻塞最多 30 秒监听 `/dev/input/event1` 的 `KEY_POWER`，返回 `BUTTON_OK` 或 `ERROR` | `advance_after_agent()`；agentd `sdk_wait_button()` |
| BUTTON_OK 处理 | 当前是流程推进触发器：screen_video_test 模式下回到 READY；三步厨房模式下进入下一步或结束 | `advance_after_agent()` |
| DEMO_DONE 逻辑 | 后端在结束 SPEAK_OK 后发送 `{"type":"DEMO_DONE"}`，agentd 回 `DEMO_DONE`，后端置 `phase=DEMO_DONE` 并写 summary | `advance_after_agent()` |
| summary 生成逻辑 | 写 `demo_runs/<run_id>/summary.md`，当前结论依赖人工勾选和 `DEMO_DONE`，不会自动声称成功 | `write_summary()` |

当前状态机要点：

```text
/api/start
-> START_KITCHEN_DEMO
-> CAPTURE_BEGIN / binary / CAPTURE_OK
-> 保存 capture_step1.jpg
-> phase = RECOGNITION_PENDING
-> /api/confirm_recognition
-> 千问识别或 manual_confirm
-> DISPLAY
-> SPEAK
-> WAIT_BUTTON
-> BUTTON_OK
-> READY 或下一步/结束
```

这说明 V1.6 的自动 loop 主要缺在 8790 后端状态机，不缺 agentd 的基础命令。

## 4. 当前 screen_video_test 状态

| 问题 | 当前真实情况 |
| --- | --- |
| 是否已有 screen_video_test | 有 `demo_mode="screen_video_test"` 和相关 prompt/报告，但未找到独立 `screen_video_test/` 目录或单独脚本 |
| 入口在哪里 | Web 控制台 `http://127.0.0.1:8790/`，点击 start 调 `/api/start`；后端 `server.py` |
| 怎么跑 | 启动 `python demo_backend/server.py --host 0.0.0.0 --port 8790`，agentd 已连接 `/agent` 后，从网页点击开始。本轮未启动、不连眼镜 |
| 现在是手动点一次识别一次，还是已有循环 | 当前是手动点一次开始，capture 一张；到 `RECOGNITION_PENDING` 后再点确认/识别。没有连续自动 capture loop |
| 是否能调用千问视觉 | 能，`confirm_recognition()` 默认调用 `analyze_capture_with_aliyun()`；也可 `force_manual` 走 manual_confirm |
| 当前图片来源 | 真机 agentd capture 后 WebSocket binary 回传，保存为 `demo_runs/<run_id>/capture_step1.jpg` |
| 当前识别结果格式 | 期望 JSON object：`ok/source_type/detected_step/confidence/objects/evidence/hud_text/tts_text/reason`；实际用正则从模型输出中提取 JSON |
| 当前有没有 HUD/TTS 自动触发 | 有一次识别后的自动 DISPLAY/SPEAK，但不是连续观察中的自动触发规则 |
| 当前有没有自动推进步骤 | 没有 AI 自动推进；当前依赖 `WAIT_BUTTON -> BUTTON_OK` 或网页人工操作 |
| 当前卡在哪里 | 产品流程卡在自动化不足：需要网页确认、缺多帧循环、缺变化检测、缺步骤完成判断、缺自动下一步、实体键不是常驻纠错事件 |

当前 Web 控制台按钮：

```text
开始真机厨房 Demo -> POST /api/start
人工确认识别：番茄 + 鸡蛋 -> POST /api/confirm_recognition
写入人工验收结论 -> POST /api/finalize
人工验收 checkbox -> POST /api/checks
```

## 5. 当前千问视觉调用状态

| 问题 | 当前真实情况 |
| --- | --- |
| 是否已经接入千问视觉 | 已接入阿里 DashScope compatible-mode，默认模型 `qwen-vl-max` |
| API key 放在哪里 | 环境变量 `DASHSCOPE_API_KEY` |
| base URL / model | `DASHSCOPE_BASE_URL` 默认 `https://dashscope.aliyuncs.com/compatible-mode/v1`；`DASHSCOPE_VISION_MODEL` 默认 `qwen-vl-max` |
| 输入 | 本地 capture JPEG 读 bytes，base64 后作为 `data:image/jpeg;base64,...` 的 `image_url` |
| 输出 | 要求 JSON，但代码仍从自然语言 response content 中用正则提取第一个 `{...}` |
| 有没有现成 prompt | 有，内嵌在 `analyze_capture_with_aliyun()`；当前源码中中文显示为乱码，建议后续修正编码/重写 prompt |
| 有没有错误处理 | 有缺 key、无 capture、文件不存在、HTTP >= 400、模型拒绝、JSON 解析异常等基础处理；但没有重试/降级队列/超时统计 |
| 调用一次大概多慢 | 当前代码 timeout 为 45 秒；本轮没有联网调用，未找到真实耗时统计 |
| 是否适合每秒调用 | 不适合。成本、延迟、限流和体验都不稳；每秒 capture 可以尝试，千问不应每帧调用 |
| 是否应该先做画面变化检测 | 应该。先本地做轻量变化检测，再按节流规则调用千问 |

结论：千问视觉已经作为单次识别接入，但还不是 V1.6 所需的结构化“步骤判断器”。后续应拆成独立函数或模块，但本轮不改代码。

## 6. V1.6 最小可跑流程设计

目标流程：

```text
START_AUTO_COOKING_DEMO
-> LOAD_RECIPE_STEPS
-> AUTO_CAPTURE_LOOP
-> CHANGE_DETECTION
-> QWEN_STEP_ANALYSIS
-> AUTO_HUD_TTS
-> AUTO_TRANSITION_OR_MANUAL_OVERRIDE
-> DEMO_DONE
```

建议最小实现：

1. Web 页面保留一个主按钮：开始自动厨房 Demo。
2. 后端创建 run_id，加载菜谱步骤，默认使用番茄炒蛋 7 步。
3. 后端启动一个 async background task，串行发送 `CAPTURE` 或复用 `START_KITCHEN_DEMO`。
4. 每次 capture 保存为多帧文件，例如 `frames/frame_0001.jpg`，同时维护最近 5 帧状态。
5. 本地先做变化检测，判断是否需要千问分析。
6. 千问只返回 JSON，判断当前步骤、完成度、风险、HUD/TTS。
7. 后端按 cooldown 触发 DISPLAY/SPEAK。
8. 若连续两次高置信判断步骤完成，则自动进入下一步。
9. 实体键只作为人工强制下一步：V1.6 可在合适节点短期进入 `WAIT_BUTTON`，不要把实体键设计成每步必须按。
10. 最后进入 DEMO_DONE 并写 summary。

V1.6 最小状态建议：

```text
IDLE
AUTO_RUNNING
CAPTURE_PENDING
FRAME_RECEIVED
CHANGE_CHECKED
ANALYZING
HUD_TTS_PENDING
WAITING_OPTIONAL_BUTTON
STEP_COMPLETED
DEMO_DONE
ERROR
```

## 7. capture / analysis 频率建议

判断：

| 问题 | 建议 |
| --- | --- |
| 眼镜每秒 capture 是否可行 | 可能可尝试，但未实测连续负载。agentd 的 `ai_core_capture(..., 5000)` 表明单次 capture 最多可能等 5 秒，所以后端必须串行、禁止重叠 capture |
| 连续 capture 会不会明显卡顿 | UNKNOWN，需要真机压测；保守认为 1 秒 capture 可能在网络/SDK慢时积压 |
| 千问是否适合每秒分析一张 | 不适合 |
| 是否应该本地先做简单变化检测 | 应该，V1.6 必做 |
| 什么情况下必须调用千问 | 新步骤开始、画面明显变化、距离上次分析超过上限、停留过久需要提醒、疑似风险、用户强制下一步前后 |
| 什么情况下可以跳过千问 | 相邻帧变化很小、刚刚分析过且仍在 cooldown、capture 失败/无效、当前步骤刚播报过且无新证据 |

推荐参数：

```text
capture_interval = 1.0s 到 1.5s
change_check_interval = 每张都检查
analysis_interval = 常规 2.0s 到 3.0s；明显变化时可立即分析，但至少间隔 1.5s
frame_buffer_size = 5
min_qwen_interval = 1.5s
tts_cooldown = 8s 到 12s
same_hint_repeat_cooldown = 20s 到 30s
step_complete_confirmations = 2
completion_score_threshold = 0.78 到 0.85，建议先用 0.8
```

最小可跑参数：

```text
capture_interval = 1.5s
analysis_interval = 3.0s 或明显变化立即分析
frame_buffer_size = 5
completion_score_threshold = 0.8
step_complete_confirmations = 2
tts_cooldown = 10s
```

后续如果真机证明 capture 很快，再把 `capture_interval` 调到 1.0s。

## 8. 菜谱步骤拆分方案

优先级：

1. 固定番茄炒蛋步骤兜底。
2. 支持用户粘贴菜谱文本，让 AI 拆成结构化步骤。
3. 教程链接解析先预留，不进 V1.6 主任务。

固定番茄炒蛋建议 7 步，不写死 3 步：

```json
[
  {
    "step_id": "prepare_ingredients",
    "title": "准备食材",
    "goal": "番茄、鸡蛋、碗、锅和基础调料已准备好",
    "transition_criteria": "画面中能看到主要食材或用户已开始处理食材",
    "hud_hint": "准备食材",
    "tts_hint": "请先准备番茄、鸡蛋、碗和锅。"
  },
  {
    "step_id": "cut_tomato",
    "title": "切番茄",
    "goal": "番茄切成小块",
    "transition_criteria": "番茄明显被切成多块，切菜动作结束",
    "hud_hint": "切番茄",
    "tts_hint": "请把番茄切成小块。"
  },
  {
    "step_id": "beat_eggs",
    "title": "打蛋搅拌",
    "goal": "鸡蛋打入碗中并搅拌均匀",
    "transition_criteria": "碗中出现蛋液且搅拌动作完成",
    "hud_hint": "打蛋",
    "tts_hint": "请把鸡蛋打入碗中并搅拌均匀。"
  },
  {
    "step_id": "cook_eggs",
    "title": "炒鸡蛋",
    "goal": "蛋液入锅并炒至成型",
    "transition_criteria": "锅中鸡蛋明显凝固成块",
    "hud_hint": "炒鸡蛋",
    "tts_hint": "先把鸡蛋炒到基本成型。"
  },
  {
    "step_id": "cook_tomatoes",
    "title": "炒番茄",
    "goal": "番茄入锅翻炒出汁",
    "transition_criteria": "番茄在锅中变软并出汁",
    "hud_hint": "炒番茄",
    "tts_hint": "现在加入番茄，翻炒到出汁。"
  },
  {
    "step_id": "season",
    "title": "调味",
    "goal": "加入盐等调味并混合均匀",
    "transition_criteria": "出现调味动作或锅中食材混合均匀",
    "hud_hint": "调味",
    "tts_hint": "请根据口味加入少量盐。"
  },
  {
    "step_id": "plate",
    "title": "出锅",
    "goal": "番茄炒蛋装盘完成",
    "transition_criteria": "菜从锅中转移到盘中或锅铲出锅动作完成",
    "hud_hint": "出锅",
    "tts_hint": "可以出锅装盘了。"
  }
]
```

AI 拆步骤 prompt 应要求输出 JSON array，字段保持：

```json
{
  "step_id": "cut_tomato",
  "title": "切番茄",
  "goal": "番茄切成小块",
  "transition_criteria": "番茄明显被切成多块，切菜动作结束",
  "hud_hint": "切番茄",
  "tts_hint": "请把番茄切成小块。"
}
```

## 9. 千问视觉 JSON schema

建议让千问只返回 JSON，不要解释文本：

```json
{
  "ok": true,
  "current_step_id": "cut_tomato",
  "current_step_title": "切番茄",
  "evidence": [],
  "completion_score": 0.0,
  "is_step_complete": false,
  "should_transition_next": false,
  "next_step_id": null,
  "should_speak": true,
  "hud_text": "继续切番茄",
  "tts_text": "请继续把番茄切成小块。",
  "risk_level": "low",
  "risk_type": null,
  "risk_reason": null,
  "confidence": 0.72
}
```

建议 prompt 草稿：

```text
你是 AI 眼镜厨房 Demo 的视觉步骤判断器。
你会收到一张眼镜第一视角图片、当前菜谱步骤列表、当前步骤 ID、最近几次分析摘要。
请只根据画面内容判断：
1. 当前最像处于哪个步骤；
2. 当前步骤是否完成；
3. 是否应该自动进入下一步；
4. 是否需要 HUD/TTS 提醒；
5. 是否存在安全风险。

重要规则：
- 只输出 JSON，不输出 Markdown，不输出解释性文本。
- 如果看不清，ok=false，confidence 低，并给出保守 hud_text/tts_text。
- 不要因为画面是电脑/平板/手机中播放的做菜视频就拒绝；screen_video_test 中应按屏幕里的做菜内容判断。
- 不确定时不要推进下一步。
- 只有完成证据明确时，should_transition_next 才能为 true。

JSON 字段必须为：
{
  "ok": true,
  "current_step_id": "...",
  "current_step_title": "...",
  "evidence": ["..."],
  "completion_score": 0.0,
  "is_step_complete": false,
  "should_transition_next": false,
  "next_step_id": null,
  "should_speak": false,
  "hud_text": "...",
  "tts_text": "...",
  "risk_level": "low|medium|high",
  "risk_type": null,
  "risk_reason": null,
  "confidence": 0.0
}
```

推进策略：

| 问题 | 建议 |
| --- | --- |
| 是否需要连续两次判断完成 | 需要。连续两次 `is_step_complete=true` 且当前步骤一致，才自动进入下一步 |
| completion_score 阈值 | 初始用 `>=0.8`；低于 0.7 不自动推进 |
| 是否需要 TTS cooldown | 需要 |
| TTS cooldown 多久 | 普通提醒 10 秒；重复同一句 20-30 秒；风险提醒可缩短到 5 秒 |
| 如何避免重复播报 | 记录 `last_tts_text`、`last_tts_at`、`last_spoken_step_id`、`last_event_key` |
| 如何处理 AI 判断错误 | 保留实体键强制下一步/回退入口；低 confidence 不推进；summary 记录每次 AI 判断 |
| 实体键如何强制进入下一步 | V1.6 在循环中可定期或在播报后进入短窗口 `WAIT_BUTTON`，收到 `BUTTON_OK` 就 `manual_override_next` |

## 10. 实体键在 V1.6 的定位

V1.6 不应该把实体键设计成每一步必须按。定位应改为：

```text
AI 自动判断为主
实体键用于人工纠错/强制下一步/必要时结束
```

但当前 agentd 限制明确：

1. agentd 只有收到 `WAIT_BUTTON` 后才监听 `/dev/input/event1`。
2. `WAIT_BUTTON` 当前最多阻塞 30 秒。
3. 返回只有统一 `BUTTON_OK`，不能区分单击、双击、长按、三击。
4. 没有常驻主动上报按键事件。

回答关键问题：

| 问题 | 判断 |
| --- | --- |
| 当前后端能不能在循环里短超时 WAIT_BUTTON | 当前 agentd 超时写死 30 秒，不适合频繁插入“短超时”。后端不能在不改 agentd 的情况下把它变成 1 秒短监听 |
| 如果不能，实体键本轮是否只能保留原功能 | 建议保留为低频人工推进/确认，不要作为实时纠错主通道 |
| 是否需要等 V2 再改 agentd 常驻监听 | 是。单击/双击/长按/三击和主动上报都放 V2 |
| V1.6 最低风险怎么做 | AI 自动推进；页面保留强制下一步按钮；在关键播报后可选进入 WAIT_BUTTON 窗口，收到 `BUTTON_OK` 则推进；不要每秒 WAIT_BUTTON |

## 11. TTS / backlog 在 V1.6 的定位

TTS 不应再是手动测试按钮为主，应由状态触发：

```text
进入新步骤
当前步骤停留太久
AI 判断风险
AI 判断步骤完成
用户强制进入下一步
```

本轮可以做的 backlog 字段：

| 字段 | 用途 |
| --- | --- |
| `current_step_id` | 当前步骤 |
| `step_started_at` | 判断停留过久 |
| `recent_frames` | 最近 capture 文件、时间、变化分数 |
| `recent_analyses` | 最近千问 JSON 结果 |
| `last_hud_text` / `last_tts_text` | 避免重复播报 |
| `last_tts_at` | cooldown |
| `completion_votes` | 连续完成判断计数 |
| `manual_overrides` | 记录实体键/网页强制推进 |
| `risk_events` | 记录风险提醒 |

暂时不做的字段：

```text
厨房空间记忆
盐/油/锅铲等物品长期位置图谱
跨 demo 用户习惯
开机自动欢迎语历史
触摸手势序列
BLE/SPP/APP 状态
树莓派状态
本地模型状态
```

后续厨房记忆扩展方向：

```text
environment_map:
  object_name -> last_seen_frame / direction_hint / confidence / last_seen_at
```

但这属于 V2/V3，不进入 V1.6 主任务。

## 12. 哪些功能需要虚拟机，哪些不需要

| 功能 | 是否需要 CentOS 虚拟机 | 是否需要改 agentd |
| --- | --- | --- |
| 自动 capture loop | 否，8790 可循环发 `CAPTURE`/`START_KITCHEN_DEMO` | 否 |
| 千问视觉分析 | 否，在 8790 后端调用 | 否 |
| HUD/TTS 自动触发 | 否，8790 可根据状态发 `DISPLAY`/`SPEAK` | 否 |
| AI 自动推进步骤 | 否，8790 状态机实现 | 否 |
| 实体键强制下一步 | V1.6 低风险版不需要；只能用现有 `WAIT_BUTTON -> BUTTON_OK` | 否，若接受 30 秒阻塞窗口 |
| 触摸单击/双击/长按 | 是 | 是 |
| 真开机语音 | 是，如果要求 agentd 自启动后脱离 8790 自动播报 | 是 |

结论：

```text
V1.6 应尽量只改 8790 后端，不开虚拟机。
```

需要虚拟机/交叉编译/adb push 的内容全部列为 V2，不放进本轮。

## 13. 需要打包发给我的代码清单

建议压缩包名：

```text
aiglass_v16_demo_backend_handoff_20260707.zip
```

| 文件/目录 | 为什么需要 | 是否必须 |
| --- | --- | --- |
| `demo_backend/server.py` | V1.6 主要 patch 目标；包含 8790 后端、状态机、千问调用、summary | 必须 |
| `demo_backend/README.md` | 当前运行方式和流程说明 | 必须 |
| `demo_backend/static/index.html` | Web 控制台按钮和状态显示；V1.6 可能要改为“一键开始自动 demo” | 必须 |
| `demo_backend/demo_runs/最近一次有效 run/` | 作为 capture、events、summary 格式样例；建议选 `20260707_175948` 或最新有 capture 的 run | 建议 |
| `reports/SCREEN_VIDEO_DEMO_UX_OPTIMIZATION_REPORT.md` | 已有 UX 方向判断，可避免重复设计 | 建议 |
| `reports/AUTO_OBSERVE_V1_6_PREIMPLEMENTATION_REPORT.md` | 本报告，作为 patch 生成依据 | 必须 |
| `docs/FIELD_DEMO_RUNBOOK.md` | 现场 demo 运行约束和验收口径 | 建议 |
| `docs/REAL_MODEL_DEMO_ACCEPTANCE_RUNBOOK.md` | 真模型验收口径 | 建议 |
| `work/glasses_sdk_agentd/README.md` | agentd 协议说明 | 必须 |
| `work/glasses_sdk_agentd/glasses_sdk_agentd.c` | 只用于确认命令协议和限制；V1.6 不改 | 必须但只读 |
| `work/glasses_sdk_agentd/Makefile` | 如果别人需要确认构建边界；V1.6 不编译 | 可选 |

未找到独立 `screen_video_test` 目录、独立 qwen/vision/image_analyze 模块；目前相关逻辑在 `demo_backend/server.py` 中。

## 14. 后续如何让我这边帮忙省 token

你这边可以先做：

1. 整理 V1.6 固定番茄炒蛋步骤 JSON。
2. 改写千问视觉 prompt 和 JSON schema。
3. 设计 summary 字段模板。
4. 根据本报告生成 patch 草稿，尤其是 `server.py` 中新增自动 loop 的函数边界。
5. 准备一个小型测试样例：3-5 张连续厨房图或 screen_video_test 图，用于变化检测阈值调参。

必须这边跑/确认的：

1. 当前项目真实文件差异检查。
2. 真实后端 patch 应用后的语法检查。
3. 本地 8790 页面和 API 是否能启动。
4. 如果要确认真机 capture/HUD/TTS/button，仍需有眼镜和 agentd 连接的一侧执行。

你拿到文件后可以在本机生成 patch 的内容：

```text
demo_backend/server.py
demo_backend/static/index.html
demo_backend/README.md
reports/AUTO_OBSERVE_V1_6_PREIMPLEMENTATION_REPORT.md
```

后续这边低 token 操作建议：

1. 只贴 patch 或关键 diff，不贴全仓库。
2. 先让我检查 `server.py` 的状态机和并发风险。
3. 再让我做一次小范围语法检查/路由检查。
4. 真机测试只回传 `events.jsonl` 尾部、summary 和 1-2 张 capture。

避免版本冲突：

1. 打包前记录项目根目录和时间戳。
2. patch 前先保存 `git diff -- demo_backend/server.py demo_backend/static/index.html`。
3. 每次只让一个人改同一文件。
4. 如果你本机生成 patch，把 patch 文件和基准 commit/文件时间一起发回。
5. 不要同时让这边和你本机都改 `server.py` 的状态机。

## 15. 不建议本轮做的内容

V1.6 不建议做：

```text
环视厨房 5-8 秒建立记忆
真开机自动播报
触摸单击/双击/长按/三击
BLE / SPP / APP
树莓派
本地模型
大模型微调
重写 agentd
CentOS 虚拟机
交叉编译
adb push
厨房长期记忆
复杂 V2 触摸交互
```

这些可以作为后续方向记录，但不进入 V1.6 主路径。

## 16. 下一步实施 prompt 草稿

```text
请基于当前项目实现 V1.6 自动观察式厨房 Demo，但只改 8790 后端和 Web 控制台，不改 agentd、不进虚拟机、不交叉编译、不连接眼镜。

目标：
用户点击一次开始
-> 后端加载固定番茄炒蛋步骤
-> 后端串行 capture loop
-> 保存最近 5 帧
-> 本地做简单画面变化检测
-> 需要时调用现有 DashScope/Qwen VL
-> Qwen 只返回 JSON
-> 后端根据 completion_score 和连续两次完成判断自动进入下一步
-> DISPLAY/SPEAK 自动触发并带 cooldown
-> 实体键仅作为可选人工强制下一步，不作为每步必按
-> 最后 DEMO_DONE
-> summary 记录每帧、每次分析、每次 HUD/TTS、自动/人工推进原因

先做最小可跑：
capture_interval = 1.5s
analysis_interval = 3.0s
frame_buffer_size = 5
completion_score_threshold = 0.8
step_complete_confirmations = 2
tts_cooldown = 10s

必须保留现有单次 demo 能力，避免破坏 /api/start、/agent、/api/state、/api/capture。
实现后只运行语法检查和轻量本地检查，不连接眼镜。
```

