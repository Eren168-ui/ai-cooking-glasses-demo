# Code Review Checklist

## Must Review

- [ ] Confirm the canonical console is `frontend/aiglass-web-console-v0` on `8791`.
- [ ] Confirm `8790` remains the backend/agent endpoint and is not used as the acceptance UI.
- [ ] Confirm real AI calls go through `backend/demo_backend/server.py`.
- [ ] Confirm `DASHSCOPE_API_KEY` is read from environment only.
- [ ] Confirm step advancement is AI vision-gated, not timer-only.
- [ ] Confirm missing frames or AI failures keep the current step.
- [ ] Confirm `STEP_DECISION` logs include source, decision, confidence/reason where available.
- [ ] Confirm HUD Chinese is rendered with the CJK font on real device.
- [ ] Confirm no `adb pull` capture path is used as demo evidence.
- [ ] Confirm SDK binaries are legally safe to publish.

## Suspicious/Demo Logic Kept For Review

| Path | Logic | Why review |
| -- | -- | -- |
| `backend/demo_backend/server.py` | `transition_mode = "timeline_assisted"` | Timeline must remain a hint only |
| `backend/demo_backend/server.py` | `timer_hint_only = True` and `maybe_timeline_transition` | Confirms timer does not advance, but reviewers should verify behavior |
| `backend/demo_backend/server.py` | `/api/auto/force_next` / `auto_force_next` | Manual demo override, not AI-driven |
| `backend/demo_backend/server.py` | manual confirmation paths | Useful for demo fallback, should not be confused with autonomous AI result |
| `frontend/aiglass-web-console-v0/server.py` | offline/replay/proxy modes | Useful for review/demo, should not be accepted as hardware proof |
| `frontend/aiglass-web-console-v0/static/app.js` | polling timers | UI refresh timers only; verify they do not drive step progression |
| `backend/demo_backend/recipe_steps/*.json` | `start_sec`/timeline fields | Must not be used as automatic completion proof |

## Highest-Priority Review Files

1. `backend/demo_backend/server.py`
2. `frontend/aiglass-web-console-v0/server.py`
3. `frontend/aiglass-web-console-v0/static/app.js`
4. `glasses/src/launcher-app/main.c`
5. `glasses/src/launcher-app/ui/screens/ui_Screen1.c`
