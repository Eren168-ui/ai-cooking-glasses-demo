# Deployment Notes

No server deployment was performed for this collection task.

## Expected Runtime Pieces

- Python backend service on `8790`.
- Web console service on `8791`, targeting the backend.
- Glasses agent process connecting to `ws://<server-or-windows-ip>:8790/agent`.
- Optional AI provider access through DashScope-compatible API.

## Ports

- `8790`: real backend and glasses WebSocket agent endpoint.
- `8791`: canonical review/acceptance web console.

## Environment Variables

- `DASHSCOPE_API_KEY`
- `DASHSCOPE_BASE_URL`
- `DASHSCOPE_VISION_MODEL`
- `GLASSES_ADB_SERIAL`
- `GLASSES_AGENT_WS`

## Not Production Ready Yet

- Secrets management is not formalized.
- HTTPS/authentication is not implemented for the console/backend.
- SDK library redistribution needs review.
- Device agent startup is still operationally manual.
- AI-gated progression must be tested on real hardware before any public demo.
- Encoding/mojibake cleanup should be done before a polished external review.
