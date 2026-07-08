# HUD Display Probe Report

Test time: 2026-06-28

## Device

```text
1fc596d25120cf7e       device product:osaig_glass model:O1_E device:o1e transport_id:1
```

## Display service

Checked on glasses:

```text
/var/run/ai_display_service
/oem/usr/bin/display-service
```

Conclusion: the active display service exists on the glasses.

## Probe app

Source:

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\display_probe.c
```

Built output:

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\work\sdk_examples_deploy\build\display_probe
```

Architecture check:

```text
ELF 32-bit LSB executable, ARM
```

Pushed path:

```text
/userdata/sdk_examples/build/display_probe
```

Run command:

```powershell
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\tools\platform-tools\adb.exe shell "chmod +x /userdata/sdk_examples/build/display_probe && cd /userdata/sdk_examples/build && ./display_probe 'AI OK'"
```

Run output:

```text
✅ [AI_DISPLAY] 已连接到显示服务
✅ [AI_DISPLAY] 息屏超时设置为 0 秒
display_probe committed text: AI OK
```

## Current status

SDK-side result: PASS.

Human confirmation: PASS. User confirmed they saw `AI OK` on the glasses HUD.

Final status: `READY`.
