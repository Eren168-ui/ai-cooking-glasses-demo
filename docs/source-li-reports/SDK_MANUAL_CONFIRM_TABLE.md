# SDK 人工核验表

状态只使用三种：`READY`、`PARTIAL`、`BLOCKED`。

- `READY`：能接 demo。
- `PARTIAL`：SDK 通路有结果，但还缺人工关键确认。
- `BLOCKED`：当前不能接 demo。

| SDK 接口 | 编译 | 推送 | 运行 | 人工确认 | 证据 | 状态 | 下一步 |
|---|---|---|---|---|---|---|---|
| camera | PASS | PASS | PASS，生成 JPEG，1920x1080 | 未最终人工确认“当前真实视角” | `work\SDK_RUNTIME_TEST_REPORT.md`，`work\sdk_test_results\capture_001.jpg` | PARTIAL | 眼镜对准当前桌面/手势，重新拍一张并打开图片确认不是旧图 |
| TTS | PASS | PASS | PASS，联网后返回 `TTS playback started` | 未人耳确认 | `work\SDK_RUNTIME_TEST_REPORT.md` | PARTIAL | 运行 `./audio_play_example -t "厨房助手已启动" -v 70 -F`，用户听到正确语音后改 READY |
| PCM audio | PASS | PASS | PASS，返回 `Audio playback started` | 未人耳确认 | `work\SDK_RUNTIME_TEST_REPORT.md`，`work\sdk_test_tone_48k_s16_mono.pcm` | PARTIAL | 播放测试音，用户听到后改 READY |
| HUD/display | PASS | PASS | PASS，`display_probe` 已连接 `/var/run/ai_display_service` 并 commit `AI OK` | 已确认看到 `AI OK` | `tools\display_probe.c`，`work\sdk_examples_deploy\build\display_probe`，`reports\HUD_DISPLAY_PROBE_REPORT.md` | READY | 接入 SDK Test Console 和后续 `glasses_sdk_agent display` |
| text event | PASS | PASS | PASS，连接 `/var/run/ai_text_event.sock` 并等待事件 | 只确认 listener，不等于主动 HUD 显示 | `work\sdk_test_results\15_text_event.out.txt` | READY | 可作为事件监听通道接入 demo，但不要把它当成 HUD 主动显示 |
| button/GPIO | PASS | PASS | PARTIAL，连接 GPIO hub，看到 active GPIO0 | 未人手按实体键确认 press/release | `work\sdk_test_results\07_gpio.out.txt` | PARTIAL | 运行 `./gpio_example`，用户按眼镜按钮，看到 press/release 后改 READY |
| record audio | PASS | PASS | PASS，复测生成 `/tmp/my_recording.pcm` 和 `/tmp/test_record_audio`，大小 96768 bytes | 文件产出已确认；可再拉回播放抽检 | `work\SDK_RUNTIME_TEST_REPORT.md` | READY | 后续 agent 封装 `record 6` 命令 |
| HTTP | PASS | PASS | PASS，联网后 `http://example.com/` 返回 200 | 不需要额外人体感官确认 | `work\SDK_RUNTIME_TEST_REPORT.md`，`work\sdk_test_results\13_http.out.txt` | READY | 后续只用稳定 URL 做健康检查 |
| WebSocket | PASS | PASS | PASS，连接 echo 服务并收发成功 | 不需要额外人体感官确认 | `work\SDK_RUNTIME_TEST_REPORT.md`，`work\sdk_test_results\14_websocket.out.txt` | READY | 可作为电脑控制眼镜 agent 的候选通道 |
| BLE | PASS | PASS | PARTIAL，眼镜端 demo 可启动并等待 ping/pong | 未用手机/Windows BLE client 配对发送 ping | `work\SDK_RUNTIME_TEST_REPORT.md`，SDK bluetooth demo docs | PARTIAL | 用 BLE 客户端发送 `sdk.demo.ping`，收到 `sdk.demo.pong` 后改 READY |
| SPP | N/A | N/A | BLOCKED，依赖 classic Bluetooth HCI 和 `bt_service` | 未能配对测试 | `work\SDK_RUNTIME_TEST_REPORT.md` | BLOCKED | 不进主线；等系统 Bluetooth HCI/`bt_service` 稳定后再测 |
| media resource | PASS | PASS | PASS，状态查询可用，camera/audio active under ai-core | 不需要人体感官确认 | `work\sdk_test_results\10_media_resource.out.txt`，`work\SDK_RUNTIME_TEST_REPORT.md` | READY | 后续 agent 的 `status` 命令可复用 |

## 现在的结论

今天可以继续推进，但不要直接跳厨房 demo。正确顺序是：

1. 先恢复 ADB 在线。
2. 补齐人工确认：camera、TTS、PCM audio、button/GPIO。
3. HUD/display 已人工确认，下一步做 SDK Test Console。
4. 设计 SDK Test Console。
5. 再封装 `glasses_sdk_agent`。
6. 最后接厨房 demo。
