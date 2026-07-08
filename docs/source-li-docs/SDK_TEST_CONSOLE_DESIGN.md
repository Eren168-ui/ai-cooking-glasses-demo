# SDK Test Console 设计

这个控制台不是最终厨房 demo，而是 SDK 能力核验台。目标是让团队不用反复手敲命令，就能验证眼镜的 camera、TTS、HUD、button、record、HTTP、WebSocket。

## 第一版范围

只做本地 Windows 控制台页面/小工具，背后调用现有 ADB 和 SDK APP。

第一版必须有：

- 文本输入：默认 `厨房助手已启动`
- TTS 按钮：让眼镜播报输入文字
- HUD 按钮：让眼镜显示输入文字，默认测试 `AI OK`
- 拍照按钮：运行 camera SDK，并把图片拉回 Windows 展示
- 等待按键按钮：运行 GPIO/button SDK，等待用户按眼镜实体键
- 录音按钮：录 6 秒并拉回 PCM 文件
- HTTP 按钮：访问 `http://example.com/`
- WebSocket 按钮：连接 echo 服务并收发测试消息
- 日志区：显示执行命令、返回结果、错误原因
- 状态区：显示 READY / PARTIAL / BLOCKED

第一版暂不做：

- 完整厨房 demo 状态机
- 菜谱逻辑
- 云端识别 UI
- SPP 修复
- 漂亮动画或复杂前端

## 命令映射

| 控制台操作 | 眼镜端命令 | 成功标准 |
|---|---|---|
| TTS | `./audio_play_example -t "<文本>" -v 70 -F` | 返回 `TTS playback started`，并由用户听到 |
| HUD | `./display_probe "AI OK"` | 程序 commit 成功，且用户在眼镜 HUD 看到 `AI OK` |
| 拍照 | `./camera_capture_example /tmp/sdk_camera_test` | 生成 JPEG，拉回后能打开 |
| 等待按键 | `./gpio_example` | 用户按键后出现 press/release |
| 录音 | `(sleep 6; echo) \| ./record_audio_example` | 生成非 0 PCM |
| HTTP | `./http_example http://example.com/` | 返回 200 |
| WebSocket | `./ws_example` | 连接并收到 echo |
| 状态 | `./media_resource_control` | 返回媒体资源状态 |

## HUD 前置条件

HUD 是第一版最大的风险点。

已知情况：

- `text_event_client` 只能证明文本事件监听通道存在。
- SDK 有 `ai_display.h` 和 Display Client API 文档。
- 本地未找到官方 `display_example`。
- 本地未找到 `src\ai_display.c`。

`display_probe` 已经完成第一版并能连接 display service commit `AI OK`。用户已肉眼确认看到 `AI OK`，HUD 状态为 `READY`，可以接入控制台按钮。当前 probe 只内置了少量英文字母点阵，控制台第一版固定显示 `AI OK`；后续要显示中文时再补字体/渲染能力。

## 推荐实现结构

```text
sdk_test_console/
  app.py                 # 本地控制台后端，执行 adb 命令
  static/
    index.html           # 简单页面
    app.js               # 调用后端接口
  outputs/
    latest_capture.jpg   # 最新拉回图片
    latest_record.pcm    # 最新录音
```

后端接口：

| 接口 | 功能 |
|---|---|
| `GET /api/device` | 执行 `adb devices -l` |
| `POST /api/tts` | TTS 播报 |
| `POST /api/display` | HUD 显示 |
| `POST /api/capture` | 拍照并拉回图片 |
| `POST /api/button` | 等待按键 |
| `POST /api/record` | 录音 |
| `POST /api/http` | HTTP 测试 |
| `POST /api/ws` | WebSocket 测试 |
| `GET /api/status` | 媒体资源状态 |

## 人工确认规则

控制台可以自动判断命令是否成功，但不能替代人的感官确认。

必须人工确认：

- TTS：是否真的听到正确语音。
- PCM：是否真的听到测试音。
- camera：图片是否真是当前眼镜视角。
- button/GPIO：是否按实体键后触发。
- HUD：是否真的看到文字。

控制台 UI 上应给每项留一个“人工已确认”标记。只有自动成功加人工确认后，状态才改成 `READY`。
