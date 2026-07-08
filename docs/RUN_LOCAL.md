# Run Local

## Python Dependencies

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo
python -m pip install -r requirements.txt
```

## Environment Variables

Copy `.env.example` conceptually into your shell environment. Do not commit a real `.env`.

Required for real AI calls:

```powershell
$env:DASHSCOPE_API_KEY="<your key>"
$env:DASHSCOPE_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
$env:DASHSCOPE_VISION_MODEL="qwen-vl-max"
```

## Backend

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo
python backend\demo_backend\server.py --host 0.0.0.0 --port 8790
```

Expected agent endpoint:

```text
ws://<WINDOWS_IP>:8790/agent
```

## Control Console

```powershell
cd C:\Users\Lenovo\Documents\Codex\ai-cooking-glasses-demo\frontend\aiglass-web-console-v0
python server.py --mode hardware_video --target http://127.0.0.1:8790 --host 127.0.0.1 --port 8791
```

Open `http://127.0.0.1:8791/`.

## Glasses Agent

Use the device/VM process documented in `backend/demo_backend/README.md`. ADB may start the agent, but the demo should use WebSocket frames and hardware events for evidence.

## Launcher Build

Launcher source is under `glasses/src/launcher-app/`. Its Makefile expects the VM toolchain at a path like:

```text
tools/linux/toolchain/arm-rockchip831-linux-uclibcgnueabihf/bin
```

The toolchain is not included in this review repo. Rebuild inside the VM/dev environment.

## Common Errors

- `agent_not_connected`: glasses agent has not connected to `8790`.
- `missing DASHSCOPE_API_KEY`: AI analysis key is not set.
- HUD shows `??`: UTF-8 bytes may be broken upstream, or LVGL font lacks glyphs. Check bytes first; if bytes are valid UTF-8, inspect font coverage.
- Browser shows the wrong page: use `8791`, not the raw `8790` backend page.
