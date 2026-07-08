# AI Cooking Glasses Demo

This repository is a review snapshot for the AI cooking glasses V1.6 demo. It collects the current Windows-side control console, real-device demo backend, glasses launcher/HUD source, SDK headers/libraries, LVGL source needed by the launcher build, helper scripts, and review documentation.

This repository is not a production deployment. It is meant for code review, dependency review, security review, and later collaboration.

## What Is Included

- `frontend/aiglass-web-console-v0/`: the canonical dark control console. Use this UI for acceptance, not the raw `8790` page.
- `backend/demo_backend/`: real-device kitchen demo backend. The glasses agent uploads JPEG frames over WebSocket; the backend calls DashScope/Qwen-VL when configured.
- `glasses/src/launcher-app/`: LVGL launcher/HUD source from the VM, including CJK font work.
- `glasses/SDK/ai_glass_sdk/`: SDK docs, headers, examples, and the small SDK libraries needed by the launcher Makefile.
- `glasses/third_party/lvgl/`: trimmed LVGL source dependency used by `launcher-app`.
- `tools/li-tools/`: helper scripts for VM/device operations.
- `docs/`: inventory, local runbook, deployment notes, security review, and code review checklist.

## Current Demo Capability

The current demo can run a local control console, connect to the real backend, accept a glasses WebSocket agent connection, request real captures, and use DashScope/Qwen-VL for visual analysis when `DASHSCOPE_API_KEY` is set.

The current demo does not yet guarantee production stability, full HUD Chinese coverage on every device build, server deployment readiness, or that every historical mock/fallback/manual path has been removed. Those items are listed for review instead of being deleted.

## Local Start

Install Python dependencies:

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo
python -m pip install -r requirements.txt
```

Start the real backend on `8790`:

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo
python backend\demo_backend\server.py --host 0.0.0.0 --port 8790
```

Start the canonical control console on `8791`:

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo\frontend\aiglass-web-console-v0
python server.py --mode hardware_video --target http://127.0.0.1:8790 --host 127.0.0.1 --port 8791
```

Open:

```text
http://127.0.0.1:8791/
```

## AI Backend

Set these environment variables before running real AI analysis:

```powershell
$env:DASHSCOPE_API_KEY="<your key>"
$env:DASHSCOPE_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
$env:DASHSCOPE_VISION_MODEL="qwen-vl-max"
```

Do not commit `.env` or real API keys. Use `.env.example` as the template.

## Glasses Connection

The backend expects the glasses-side agent to connect to:

```text
ws://<WINDOWS_IP>:8790/agent
```

The current agent start command is documented in `backend/demo_backend/README.md`. ADB may be used to start the agent process, but the demo evidence path must not rely on `adb pull` or adb-driven step advancement.

## HUD Verification

Review `glasses/src/launcher-app/lv_conf.h`, `glasses/src/launcher-app/ui/fonts/`, and `glasses/src/launcher-app/tools/`. The CJK font snapshot includes `ui_font_cjk_30.c` and GB2312 character generation scripts. HUD display on real hardware still needs device-side verification after rebuild and push.

## AI Vision-Driven Verification

For acceptance, confirm all of the following:

- `timer_hint_only` remains true.
- `STEP_DECISION` events show AI decision source when steps advance.
- No step advances only because `start_sec`, `end_sec`, transcript text, or a fixed timer elapsed.
- If frames are missing or AI is unavailable, the backend stays on the current step and records the failure.

## Biggest Current Risks

- Historical manual/demo/fallback paths still exist and need review.
- The canonical console contains some older mojibake display strings that should be normalized later.
- The SDK binary libraries are retained for build compatibility; license/redistribution must be checked before public release.
- VM toolchain is not included, so launcher rebuild requires recreating the documented VM/toolchain environment.
