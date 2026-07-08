# Integration Notes

## 端口分工

- `8790` 留给真实眼镜 `demo_backend`。
- `8791` 是本 Web 控制台。
- 眼镜 `agentd` 不连接 `8791`。
- 眼镜 `agentd` 应连接 `ws://<Windows_IP>:8790/agent`。
- 视频真机测试时，电脑/平板播放视频，用户戴眼镜看屏幕；真实图像仍必须从眼镜进入 `8790`。

## 对接策略

本控制台当前提供完整 offline / replay 演示链路，并预留 proxy 入口对接 `8790`。

`hardware_video` 模式是当前最重要的真机替代测试：

- 视频代替厨房现场。
- 眼镜硬件必须真实参与。
- Web 控制台只记录证据，不把网页播放或网页识别当作眼镜成功。

后续如果真实后端 API 与本控制台期望不一致，只改 adapter：

- 保持 UI 调用本控制台 API。
- 在 `/api/real/*` 或新的 adapter 层内转换真实后端协议。
- 不重写 UI。
- 不把 target 后端缺失 API 包装成成功。

## 真机验收边界

只有完成以下人工验收后，才允许修改 summary 结论：

- 眼镜实际拍照或真实图像链路确认。
- 图片/视频帧通过真实链路回传。
- HUD 被用户看到。
- TTS 被用户听到。
- 实体键参与主流程。
- 真实后端收到 `DEMO_DONE`。

在此之前，不能写真机成功结论。

`hardware_video` 模式 6 项证据都完成时，summary 只允许写：

```text
REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING
```

它表示“戴眼镜看视频时，硬件交互链路通过”。它不表示真实厨房做菜已经验收。真实 Demo 拍视频时，仍要由人戴眼镜在厨房里实际做菜，再保存新的证据包。
## Current adapter status

This console now adapts its reserved `/api/real/*` endpoints to the real local backend at port 8790.

Real backend:

```text
C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\server.py
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

Agent path and connection:

```text
/userdata/glasses_agent/glasses_sdk_agentd
ws://<Windows_IP>:8790/agent
```

Port split:

```text
8790 = real demo_backend + glasses agentd WebSocket
8791 = web console only
```

Current mapping:

- `GET /api/real/state` -> `GET 8790/api/state`
- `POST /api/real/start_demo` -> `POST 8790/api/start`
- `POST /api/real/manual_confirm` -> `POST 8790/api/confirm_recognition`
- `GET /api/real/events` -> `GET 8790/api/state`, then read `state.events`
- `POST /api/real/send_step` -> intentionally unsupported, because the real 8790 flow advances with real glasses `BUTTON_OK`
- `POST /api/real/demo_done` -> state check only; 8791 does not fake `DEMO_DONE`

Known real 8790 events used by this console:

- capture/frame: `CAPTURE_OK`, `CAPTURE_BINARY_RECEIVED`, `CAPTURE_SAVED`
- HUD: `DISPLAY_OK`
- TTS: `SPEAK_OK`
- physical button: `BUTTON_OK`
- flow end: `DEMO_DONE`

The console can automatically mark checklist items from these real events, but field validation is still human-centered: the wearer must confirm that HUD was visible and TTS was audible on the glasses. If only the browser or local logs show success, mark it as local software validation, not real hardware validation.
