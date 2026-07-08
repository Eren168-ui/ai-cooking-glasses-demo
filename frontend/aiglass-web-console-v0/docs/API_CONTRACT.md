# API Contract

本文件描述 Web 控制台自身 API，以及当前期望的真机后端 adapter API。

## 控制台 API

### `GET /api/health`

返回控制台健康状态、当前 mode、默认控制台端口 `8791` 和真实后端保留端口 `8790`。

### `GET /api/state`

返回当前控制台状态，包括：

- `mode`
- `target`
- `connection_status`
- `run_id`
- `current_step`
- `manual_confirm`
- `auto_model_configured`
- `image_source`
- `is_real_glasses_capture`
- `demo_done_received`

### `POST /api/mode`

请求：

```json
{
  "mode": "offline",
  "target": "http://127.0.0.1:8790"
}
```

## Current real 8790 adapter contract

The current local real glasses backend is:

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\server.py
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

The glasses `agentd` must keep connecting to:

```text
ws://<Windows_IP>:8790/agent
```

The 8791 console must not make the glasses connect to 8791. Port 8791 only controls, observes, and saves evidence.

| 8791 API | Real 8790 API | Meaning |
| --- | --- | --- |
| `GET /api/real/state` | `GET /api/state` | Read real backend state and map real events into the 8791 checklist. |
| `POST /api/real/start_demo` | `POST /api/start` | Start a real backend run. This should trigger the 8790 -> agentd flow. |
| `POST /api/real/manual_confirm` | `POST /api/confirm_recognition` | Confirm manual recognition and let 8790 start the HUD/TTS/button flow. |
| `GET /api/real/events` | `GET /api/state` | 8790 has no separate events endpoint; events are read from `state.events`. |
| `POST /api/real/send_step` | no supported real endpoint | Returns `409 real_backend_step_selection_not_supported`; 8791 must not fake arbitrary step selection. |
| `POST /api/real/demo_done` | `GET /api/state` | Accepted only when 8790 already reports `phase=DEMO_DONE` or a `DEMO_DONE` event. |

Mapped real event names:

| 8790 event/check | 8791 evidence key |
| --- | --- |
| `CAPTURE_OK` / `CAPTURE_SAVED` / `manual_checks.real_capture` | `is_real_glasses_capture` |
| `CAPTURE_BINARY_RECEIVED` | `websocket_binary_received` |
| `DISPLAY_OK` / `manual_checks.saw_hud` | `hud_seen_by_user` |
| `SPEAK_OK` / `manual_checks.heard_tts` | `tts_heard_by_user` |
| `BUTTON_OK` / `manual_checks.pressed_button` | `physical_button_used` |
| `DEMO_DONE` / `phase=DEMO_DONE` | `demo_done_received` |

Important boundary: `DISPLAY_OK` and `SPEAK_OK` mean the real SDK/backend reported success. Final field validation still needs a person wearing the glasses to confirm that HUD text was actually visible and TTS was actually heard. Without complete real hardware evidence, the console must not write `REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING`.

`mode` 必须是 `offline`、`replay`、`hardware_video` 或 `proxy`。

### `POST /api/start_demo`

创建新的 `run_id`，重置事件，并进入第一步 `inspect_ingredients`。

### `POST /api/load_replay_image`

支持两种方式：

```json
{
  "filename": "kitchen-counter-sample.svg"
}
```

或 multipart form 上传字段：

```text
image=<file>
```

加载后会切换到 `replay`，并设置：

```text
is_real_glasses_capture=false
```

### `POST /api/video_source`

记录这次视频真机测试使用的视频素材。视频文件不会被提交到 GitHub；本地文件只在浏览器里播放。

请求：

```json
{
  "kind": "stock_page",
  "title": "Mixkit cooking pan test",
  "url": "https://mixkit.co/free-stock-video/cook-preparing-something-in-a-pan-43059/",
  "notes": "戴眼镜看屏幕播放的视频"
}
```

`kind` 可选：

- `url`: 可直接播放的视频文件链接，例如 `.mp4`。
- `local_file`: 浏览器本地选择的视频文件。
- `stock_page`: 素材网页链接，例如 Mixkit / Pexels / Pixabay 页面。
- `none`: 清空或暂不记录。

调用后会切换到 `hardware_video`，并设置：

```text
not_real_kitchen_cooking_demo=true
```

### `POST /api/hardware_event`

记录戴眼镜看视频时，真实硬件链路已经发生的证据事件。

请求：

```json
{
  "event_type": "hud_seen",
  "note": "眼镜上已显示下一步字幕"
}
```

`event_type` 可选：

- `glasses_frame`: 后端收到眼镜真实画面。
- `websocket_binary`: 图片/视频帧通过真实链路回传。
- `hud_seen`: 眼镜 HUD 字幕显示。
- `tts_heard`: 眼镜 TTS 播报。
- `physical_button`: 实体键参与推进。
- `demo_done`: 真实链路收到 DEMO_DONE。

只有以上 6 项全部记录后，summary 才会写：

```text
hardware_status=hardware_video_interaction_verified
final_conclusion=REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING
```

这只表示“戴眼镜看视频”的硬件交互测试通过，不表示真实厨房做菜已验收。

### `POST /api/manual_confirm`

请求：

```json
{
  "value": true,
  "note": "人工确认食材"
}
```

manual_confirm 只表示人工确认，不表示自动识别。

### `POST /api/send_step`

请求：

```json
{
  "step": "heat_pan"
}
```

可用 step：

- `step_01_prepare_ingredients`
- `step_02_wash_tomato`
- `step_03_cut_tomato`
- `step_04_beat_eggs`
- `step_05_heat_pan_oil`
- `step_06_fry_egg`
- `step_07_remove_egg`
- `step_08_fry_tomato`
- `step_09_season`
- `step_10_add_egg_back`
- `step_11_reduce_sauce`
- `step_12_plate`

### `POST /api/simulate_button`

请求：

```json
{
  "button": "BUTTON_OK"
}
```

该接口只模拟按钮，不表示眼镜实体键已使用。

### `POST /api/demo_done`

记录 `demo_done_received=true`，但在未验收真机前仍不能判定成功。

### `POST /api/save_summary`

保存：

- `demo_runs/<run_id>/summary.json`
- `demo_runs/<run_id>/summary.md`

offline / replay summary 固定包含：

```text
not_real_glasses_demo=true
hardware_status=offline
final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE
```

不会写真机成功结论。

### `POST /api/reset`

重置控制台内存状态。

### `GET /api/events`

返回事件时间线。

### `GET /api/runs`

返回 `demo_runs` 中已有证据包列表。

### `GET /api/runs/<run_id>/summary`

返回指定 run 的 summary JSON 和 Markdown。

### `GET /api/runs/<run_id>/image`

返回指定 run 的 replay 图片。如果没有图片，返回 `404`。

## Proxy 预留 API

本控制台预留以下 API：

- `GET /api/real/state`
- `POST /api/real/start_demo`
- `POST /api/real/manual_confirm`
- `GET /api/real/events`
- `POST /api/real/send_step`
- `POST /api/real/demo_done`

当前 adapter 默认转发到 target 的同名控制台式 API：

- `GET <target>/api/state`
- `POST <target>/api/start_demo`
- `POST <target>/api/manual_confirm`
- `GET <target>/api/events`

如果真实 `demo_backend` 当前 API 不一致，后续只需要改 adapter，不需要重写 UI。

如果 target 后端没有对应 API，返回：

```json
{
  "ok": false,
  "error": "target_api_not_available",
  "message": "当前真机后端没有这个 API，需要后续做 adapter"
}
```
