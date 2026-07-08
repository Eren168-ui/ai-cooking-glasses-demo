# GLASSES_SDK_AGENTD_V2_REPORT

## 1. V1 and V2 difference

V1 is `glasses_sdk_agent`, a short-lived command line tool. Each command is normally started through `adb shell`, for example:

```sh
/userdata/glasses_agent/glasses_sdk_agent speak "hello"
```

V2 is `glasses_sdk_agentd`, a resident glasses-side process. It starts once, connects to a Windows WebSocket backend, then receives JSON commands over WebSocket.

## 2. Does V2 still depend on ADB?

V2 does not depend on ADB for each demo step.

ADB is still used for:

- push/install
- first start
- log collection
- restart after crash

Verified: after starting `glasses_sdk_agentd`, Windows ran `adb kill-server`; the WebSocket backend still received the full `RUN_DEMO` result stream including `DEMO_DONE`.

## 3. Is the Agent resident?

Yes. `glasses_sdk_agentd` starts and stays in `ws_client_run()`.

Startup command:

```sh
adb shell "nohup /userdata/glasses_agent/glasses_sdk_agentd --server ws://<private_ip>:8788/agent > /tmp/glasses_sdk_agentd_v2_rundemo.log 2>&1 &"
```

Verified startup log:

```text
AGENTD_STARTED
WS_CONNECTED
```

## 4. How Windows sends commands

Windows runs a WebSocket server:

```sh
python tools/agentd/ws_agent_server.py --host 0.0.0.0 --port 8788 --command RUN_DEMO --wait 180
```

The glasses agent connects to:

```text
ws://<private_ip>:8788/agent
```

Supported command messages:

```json
{"type":"PING"}
{"type":"STATUS"}
{"type":"SPEAK","text":"鍘ㄦ埧鍔╂墜宸插惎鍔?}
{"type":"DISPLAY","text":"AI OK"}
{"type":"CAPTURE"}
{"type":"WAIT_BUTTON"}
{"type":"RUN_DEMO"}
```

## 5. Can demo runtime execute `adb kill-server`?

Yes.

Test performed:

1. Start Windows WebSocket server on port `8788`.
2. Start `glasses_sdk_agentd` once through ADB.
3. Run `adb kill-server`.
4. Continue observing WebSocket server output.

Result: WebSocket server received the full flow through `DEMO_DONE`.

## 6. Can `RUN_DEMO` be completed by the Agent itself?

Yes. Windows sent only one command:

```json
{"type":"RUN_DEMO"}
```

Agent then executed its internal fixed flow:

```text
DISPLAY_OK
SPEAK_OK
CAPTURE_OK:/userdata/glasses_agent/captures/capture_302.jpg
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

This was not driven by repeated `adb shell` calls.

## 7. Build and file result

Build path:

```sh
cd ~/aiglass_setup/sdk_build/ai_glass_sdk/examples/glasses_sdk_agentd
make clean
make
file ../build/glasses_sdk_agentd
```

Verified result:

```text
../build/glasses_sdk_agentd: ELF 32-bit LSB executable, ARM, version 1 (SYSV), dynamically linked (uses shared libs), not stripped
```

Installed glasses path:

```text
/userdata/glasses_agent/glasses_sdk_agentd
```

Installed size:

```text
1090232 bytes
```

## 8. Current blocker

No blocker for V2 minimum goal.

Known limits:

- Chinese HUD text is not fully rendered by the tiny built-in ASCII framebuffer font, so V2 demo uses ASCII HUD labels such as `STEP 1 EGGS`; Chinese TTS works through SDK TTS.
- The included Windows WebSocket backend is a minimal acceptance-test tool, not a production backend.
- Continuous 3-round soak was not performed because the current instruction explicitly said not to do stability testing.
