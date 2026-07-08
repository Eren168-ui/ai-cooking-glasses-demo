# ADB_FREE_DEMO_RUNTIME_PLAN

## Goal

Demo runtime should not call `adb shell` for every glasses action.

The runtime path is:

```text
Windows backend WebSocket server
        ^
        |
glasses_sdk_agentd on glasses
        |
        +-- official SDK: display / TTS / camera / GPIO button
```

## What ADB is still allowed to do

ADB remains allowed for:

- installing `/userdata/glasses_agent/glasses_sdk_agentd`
- first starting the daemon
- collecting `/tmp/glasses_sdk_agentd*.log`
- restarting after a crash

ADB is not used for:

- each display command
- each TTS command
- each capture command
- each button wait
- `RUN_DEMO` internal steps

## Minimal V2 startup

On Windows:

```bat
python tools\agentd\ws_agent_server.py --host 0.0.0.0 --port 8788 --command RUN_DEMO --wait 180
```

On glasses, started once:

```bat
adb shell "nohup /userdata/glasses_agent/glasses_sdk_agentd --server ws://<private_ip>:8788/agent > /tmp/glasses_sdk_agentd_v2_rundemo.log 2>&1 &"
```

After `WS_CONNECTED`, demo control happens through WebSocket.

## Acceptance evidence

The WebSocket server sent:

```json
{"type":"RUN_DEMO"}
```

The server received:

```text
STATUS ok
DISPLAY_OK
SPEAK_OK
CAPTURE_OK
DISPLAY_OK
SPEAK_OK
BUTTON_OK
DISPLAY_OK
SPEAK_OK
BUTTON_OK
DISPLAY_OK
SPEAK_OK
DEMO_DONE
```

`adb kill-server` was executed after agent startup, and the WebSocket result stream still completed.

## Next implementation step

Replace the temporary `tools/agentd/ws_agent_server.py` acceptance-test script with the real Windows backend command router. Keep the wire protocol stable:

```json
{"type":"SPEAK","text":"..."}
{"type":"DISPLAY","text":"..."}
{"type":"CAPTURE"}
{"type":"WAIT_BUTTON"}
{"type":"RUN_DEMO"}
```

The glasses-side daemon should remain the owner of the SDK calls and of the fixed `RUN_DEMO` sequence.
