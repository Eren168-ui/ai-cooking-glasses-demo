# GLASSES_SDK_AGENT_V1_REPORT

## 1. Reused official examples

- TTS: `examples/audio_play_example/audio_play_example.c`
- HUD/display: official `ai_display.h` API plus the already tested local `tools/display_probe.c` drawing path
- Button: `examples/gpio_example/gpio_example.c`
- Camera: `examples/camera_capture_example/camera_capture_example.c`

## 2. Command to SDK mapping

| Agent command | SDK call |
| --- | --- |
| `status` | `ai_audio_init`, `ai_audio_get_resource_status`, `ai_audio_cleanup` |
| `speak "text"` | `ai_audio_init`, `ai_audio_play_tts`, `ai_audio_cleanup` |
| `display "text"` | `ai_display_init`, `ai_display_connect`, `ai_display_get_framebuffer`, `ai_display_commit_frame`, `ai_display_cleanup` |
| `wait_button` | `ai_gpio_hub_client_create`, `ai_gpio_hub_client_connect`, `ai_gpio_hub_client_subscribe_all`, GPIO press callback |
| `capture` | `ai_core_init`, `ai_core_capture`, `ai_core_free_data`, `ai_core_cleanup` |

## 3. Build command

Target path in CentOS VM:

```sh
cd ~/aiglass_setup/sdk_build/ai_glass_sdk/examples/glasses_sdk_agent
make clean
make
```

The Makefile uses:

```sh
arm-rockchip831-linux-uclibcgnueabihf-gcc -Wall -g -O2 -std=gnu99 -D_GNU_SOURCE -DLINUX -DOS_LINUX -I../../include -o ../build/glasses_sdk_agent glasses_sdk_agent.c ../../lib/libai_glass_sdk.a -lpthread -lrt -lm
```

## 4. `file` result

Run after build:

```sh
file ../build/glasses_sdk_agent
```

Expected:

```text
../build/glasses_sdk_agent: ELF 32-bit LSB executable, ARM, EABI5, dynamically linked
```

Verified result on CentOS VM `<private_ip>`:

```text
../build/glasses_sdk_agent: ELF 32-bit LSB executable, ARM, version 1 (SYSV), dynamically linked (uses shared libs), not stripped
```

## 5. ADB push command

After Windows ADB sees the glasses:

```bat
adb shell "mkdir -p /userdata/glasses_agent"
adb push ..\build\glasses_sdk_agent /userdata/glasses_agent/glasses_sdk_agent
adb shell "chmod +x /userdata/glasses_agent/glasses_sdk_agent"
```

Final glasses path:

```text
/userdata/glasses_agent/glasses_sdk_agent
```

Verified push result:

```text
1 file pushed, 0 skipped
-rwxrwxrwx 175092 /userdata/glasses_agent/glasses_sdk_agent
```

## 6. Glasses-side test commands

```sh
/userdata/glasses_agent/glasses_sdk_agent status
/userdata/glasses_agent/glasses_sdk_agent speak "hello"
/userdata/glasses_agent/glasses_sdk_agent display "AI OK"
/userdata/glasses_agent/glasses_sdk_agent wait_button
/userdata/glasses_agent/glasses_sdk_agent capture
```

Expected outputs:

```text
STATUS_OK
SPEAK_OK
DISPLAY_OK
BUTTON_OK
CAPTURE_OK:/tmp/glasses_agent_capture.jpg
```

Verified command results:

```text
status       -> STATUS_OK
display      -> DISPLAY_OK
speak        -> SPEAK_OK
capture      -> CAPTURE_OK:/tmp/glasses_agent_capture.jpg
wait_button  -> BUTTON_OK
```

Capture file was pulled to Windows as `outputs/glasses_agent_capture.jpg`, size `116100` bytes, JPEG header `ffd8ffe000104a464946`.

Button fix note: official `gpio_example` showed GPIO Hub had `GPIO0(..., pressed)` as the current state but did not emit a new edge event during the waiting window. `wait_button` now checks the current active GPIO state first, then subscribes for later PRESS/RELEASE events if no GPIO is already pressed.

## 7. Manual confirmation result

- TTS SDK path: user manually confirmed hearing TTS audio from SDK Test Console.
- HUD SDK path: user manually confirmed seeing `AI OK` from the tested HUD/display probe.
- Camera SDK path: SDK capture produced valid JPEG files in the previous test flow.
- Button SDK path: agent connected to GPIO Hub and returned `BUTTON_OK` after adding current-state detection for already-pressed GPIOs.

Current conclusion: TTS, HUD/display, camera, and button are wrapped and verified through the unified agent. The earlier "no response" behavior remains most consistent with ADB/USB connection instability or service runtime state, not proof that the SDK APIs are invalid.

## 8. Next step: WebSocket resident agent

V1 is a short-lived command line agent launched through ADB. After V1 is built and each command is confirmed, convert it into a resident process:

1. Start one long-running `glasses_sdk_agentd` on the glasses.
2. Open a WebSocket server or client channel using the SDK project's existing WebSocket example pattern.
3. Accept JSON commands such as `{"cmd":"speak","text":"hello"}`.
4. Dispatch to the same TTS/HUD/button/camera wrapper functions already written in v1.
5. Return unified JSON results such as `{"ok":true,"code":"SPEAK_OK"}`.
6. Keep ADB only for install, restart, and log collection, reducing dependence on unstable USB sessions during normal demo control.
