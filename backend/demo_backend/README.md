# Real Kitchen Demo Backend

This backend is the real-device minimum kitchen loop controller.

It does not use mock images and does not use `adb pull` as the image return path. The glasses agent uploads the JPEG over WebSocket binary frames.

## Start

```sh
python demo_backend/server.py --host 0.0.0.0 --port 8790
```

Open:

```text
http://127.0.0.1:8790/
```

Start the glasses agent once:

```bat
adb shell "nohup /userdata/glasses_agent/glasses_sdk_agentd --server ws://<Windows_IP>:8790/agent > /tmp/glasses_sdk_agentd_kitchen.log 2>&1 &"
```

After that, use the page to start and drive the demo.

## Flow

1. Click `开始真机厨房 Demo`.
2. Glasses perform real capture and upload JPEG over WebSocket.
3. Backend saves `demo_runs/<timestamp>/capture_step1.jpg`.
4. Page stops at `RECOGNITION_PENDING`.
5. Human confirms `番茄 + 鸡蛋`, setting `vision_mode=manual_confirm`.
6. Backend sends `DISPLAY`, `SPEAK`, and `WAIT_BUTTON` step by step.
7. User advances each step with the glasses physical button.
8. Backend writes evidence under `demo_runs/<timestamp>/`.

Only after all manual checkboxes are ticked and `DEMO_DONE` is received can the summary conclude `MANUAL_DEMO_OK`.

## V1.6 Auto Observe Demo

V1.6 keeps the old manual endpoints and adds an automatic observe loop:

```text
POST /api/auto/start
POST /api/auto/stop
POST /api/auto/pause
POST /api/auto/resume
POST /api/auto/force_next
POST /api/auto/repeat_tts
GET  /api/auto/state
```

The auto loop uses the existing glasses agent protocol only. It does not modify
`glasses_sdk_agentd`, does not require a VM, and does not require cross
compilation.

Default V1.6 parameters:

```text
capture_interval_seconds = 1.5
analysis_interval_seconds = 3.0
frame_buffer_size = 5
min_qwen_interval_seconds = 1.5
completion_score_threshold = 0.8
step_complete_confirmations = 2
tts_cooldown_seconds = 10
same_tts_repeat_cooldown_seconds = 25
max_demo_duration_seconds = 240
max_capture_failures = 3
```

If no glasses agent is connected, `POST /api/auto/start` returns:

```json
{"ok": false, "error": "agent_not_connected"}
```

This is intentional; the backend must not pretend that real capture succeeded.
