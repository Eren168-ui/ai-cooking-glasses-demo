# Project Inventory

| Module | Path | Purpose | Current status | Risk |
| -- | -- | -- | -- | -- |
| Canonical web console | `frontend/aiglass-web-console-v0/` | Stable dark acceptance console on `8791` | Collected from Windows project | Some UI strings are mojibake; must not be replaced by old consoles |
| Real demo backend | `backend/demo_backend/` | Real-device WebSocket backend, capture handling, Qwen-VL analysis, auto observe loop | Collected from Windows `li/demo_backend` | Contains manual and timeline-assisted paths requiring review |
| Recipe steps | `backend/demo_backend/recipe_steps/` | Cooking step definitions and assets metadata | Collected | `start_sec`/timeline fields must remain hint-only |
| Glasses launcher/HUD | `glasses/src/launcher-app/` | LVGL HUD app, UI screens, fonts, Makefile | Collected from VM | Needs VM toolchain to rebuild and device verification |
| HUD CJK font work | `glasses/src/launcher-app/ui/fonts/`, `glasses/src/launcher-app/tools/` | GB2312/CJK font generation and generated LVGL font | Collected | Font size and glyph coverage need follow-up trimming/verification |
| AI glasses SDK | `glasses/SDK/ai_glass_sdk/` | SDK headers, docs, examples, link libraries | Collected from VM | Binary `.a/.so` retained; review redistribution policy |
| LVGL dependency | `glasses/third_party/lvgl/` | Trimmed LVGL source used by launcher Makefile | Collected from VM | Third-party license/version should be pinned |
| Helper tools | `tools/li-tools/` | Remote VM/device helper scripts and small C probes | Collected | Scripts expect env vars such as `GLASS_VM_PASSWORD` |
| Historical docs/reports | `docs/source-li-docs/`, `docs/source-li-reports/` | Prior runbooks, status reports, implementation notes | Collected | Some docs may contain stale status or mojibake |
| Release artifacts note | `release-artifacts/README.md` | Lists excluded binaries, logs, captures, toolchains | Created | Real deployment artifacts are intentionally absent |

## Candidate Directories Found

- `C:\Users\Lenovo\Documents\Codex\2026-06-26\aiglass-web-console-v0`: belongs to this project; canonical console.
- `C:\Users\Lenovo\Documents\Codex\2026-06-26\li`: belongs to this project; backend, docs, tools, reports, archives.
- `C:\Users\Lenovo\Documents\Codex\2026-06-26\wo-y`: contains zip outputs only; not copied.
- VM `~/aiglass_setup/AIGLASS_DEV_ENV-main/OpenSource-Ai-Glasses`: belongs to this project; launcher/SDK/LVGL source.
- `C:\Users\Lenovo\Documents\Codex\2026-06-07\...\ai-glasses-raspberry-cloud-mvp`: related older Raspberry Pi MVP; not copied into this review snapshot.
- `C:\Users\Lenovo\Desktop\OpenSource-Ai-Glasses-main`: related upstream/dev environment candidate; not copied because VM source was more current for launcher work.

## Special Notes

- Real AI backend calls are in `backend/demo_backend/server.py`, functions `analyze_capture_with_aliyun` and `analyze_auto_capture_with_aliyun`.
- The web acceptance console is `frontend/aiglass-web-console-v0/static/index.html`, run through `frontend/aiglass-web-console-v0/server.py`.
- Launcher source is `glasses/src/launcher-app/`.
- Font repair files are under `glasses/src/launcher-app/tools/` and `glasses/src/launcher-app/ui/fonts/`.
- Transcript/timeline/mock/fallback/manual logic exists and is listed in `CODE_REVIEW_CHECKLIST.md`.
