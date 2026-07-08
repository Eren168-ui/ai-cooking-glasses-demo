# AUTO_OBSERVE_V1_6_IMPLEMENTATION_REPORT

## 1. 修改了哪些文件

| 文件 | 改动 |
| --- | --- |
| `demo_backend/server.py` | 新增 V1.6 自动观察状态、番茄炒蛋 7 步菜谱、capture loop、frame buffer、变化检测、千问 JSON 分析、TTS cooldown、自动推进、V1.6 API、summary 字段 |
| `demo_backend/static/index.html` | 重写为干净 UTF-8 控制台；保留旧按钮，新增 V1.6 自动 Demo 控制区和状态显示 |
| `demo_backend/README.md` | 追加 V1.6 API、默认参数和无 agent 错误返回说明 |
| `reports/AUTO_OBSERVE_V1_6_IMPLEMENTATION_REPORT.md` | 本实现报告 |

未修改：

```text
work/glasses_sdk_agentd/glasses_sdk_agentd.c
agentd 协议
SDK
CentOS 虚拟机
交叉编译配置
ADB / push 流程
```

## 2. 备份目录

```text
backups/v1_6_auto_observe_20260707_202006/
```

已备份：

```text
demo_backend/server.py
demo_backend/static/index.html
demo_backend/README.md
```

## 3. 新增 API

保留旧接口：

```text
GET  /
GET  /agent
GET  /api/state
POST /api/start
POST /api/confirm_recognition
POST /api/checks
POST /api/finalize
POST /api/tts
GET  /api/capture
```

新增 V1.6 接口：

```text
POST /api/auto/start
POST /api/auto/stop
POST /api/auto/pause
POST /api/auto/resume
POST /api/auto/force_next
POST /api/auto/repeat_tts
GET  /api/auto/state
```

无眼镜 agent 连接时：

```json
{"ok": false, "error": "agent_not_connected"}
```

## 4. 新增状态字段

`GET /api/state` 现在包含：

```text
auto_observe_v1_6
```

`GET /api/auto/state` 返回：

```text
mode
running
paused
phase
started_at
stopped_at
current_step_index
current_step_id
current_step_title
last_frame_file
last_change_score
last_qwen_result
last_error
completion_votes
frames
recent_analyses
events
counters
config
recipe_steps_count
```

计数器：

```text
total_frames_captured
total_frames_analyzed
auto_transitions_count
manual_override_count
safety_alert_count
tts_events_count
hud_events_count
qwen_calls_count
capture_failures_count
```

## 5. capture loop 怎么跑

`POST /api/auto/start` 会创建后台 async task：

```text
reset_auto_state
-> 创建 run_id
-> 进入番茄炒蛋第 1 步
-> 串行发送 CAPTURE
-> 等待 WebSocket binary + CAPTURE_OK
-> 保存 demo_runs/<run_id>/frames/frame_000001.jpg
-> 更新最近 5 帧 frame buffer
-> 变化检测
-> 必要时调用千问
-> 自动 HUD/TTS
-> 满足条件自动推进
-> DEMO_DONE 或 stop
```

关键保护：

```text
不并发 capture
上一张没回来不发下一张
capture timeout = 10s
max_capture_failures = 3
max_demo_duration_seconds = 240
```

## 6. 千问调用策略

V1.6 没有每张图都发千问。触发条件：

```text
第一次 frame
距离上次分析超过 analysis_interval_seconds
change_score >= change_threshold
但必须满足 min_qwen_interval_seconds
```

千问输入：

```text
当前 frame 的 base64 data:image/jpeg
当前菜谱步骤
全部步骤
最近 3 次分析摘要
```

千问输出要求为 JSON：

```json
{
  "ok": true,
  "current_step_id": "cut_tomato",
  "current_step_title": "切番茄",
  "evidence": [],
  "completion_score": 0.0,
  "is_step_complete": false,
  "should_transition_next": false,
  "next_step_id": null,
  "should_speak": true,
  "hud_text": "继续切番茄",
  "tts_text": "请继续把番茄切成小块。",
  "risk_level": "low",
  "risk_type": null,
  "risk_reason": null,
  "confidence": 0.72
}
```

如果 `DASHSCOPE_API_KEY` 缺失，后端记录分析失败，不伪装识别成功。

## 7. 画面变化检测怎么做

优先使用 Pillow：

```text
打开相邻两帧
转灰度
缩小到 64x36
ImageChops.difference
ImageStat 平均差异
输出 change_score
```

如果没有 Pillow：

```text
使用标准库读取 JPEG bytes
按采样步长计算平均 byte 差异
仍输出 change_score
```

默认：

```text
change_threshold = 8.0
```

## 8. TTS cooldown 怎么做

自动 TTS 触发：

```text
开始自动 demo
进入新步骤
千问要求 should_speak
风险提醒
自动完成步骤
用户强制下一步
重复上一条语音
```

节流：

```text
tts_cooldown_seconds = 10
same_tts_repeat_cooldown_seconds = 25
风险提醒 force=True，可打断 cooldown
repeat_tts force=True
```

## 9. 自动推进怎么做

自动推进条件：

```text
连续 2 次同一步 is_step_complete=true
should_transition_next=true
completion_score >= 0.8
confidence >= 0.65
```

满足后：

```text
auto_transitions_count + 1
进入下一步
DISPLAY 下一步 hud_hint
SPEAK 下一步 tts_hint
```

低置信度不推进。

## 10. 实体键本轮怎么处理

本轮不做常驻实体键监听，也不改 agentd。

V1.6 当前提供：

```text
页面“强制下一步”按钮 -> POST /api/auto/force_next
保留旧 WAIT_BUTTON 逻辑，不删除
不在自动循环中频繁 WAIT_BUTTON，避免 30 秒阻塞
```

实体键单击/双击/长按/三击和常驻监听仍属于 V2。

## 11. 是否修改 agentd

否。

## 12. 是否需要虚拟机

否。

## 13. 是否交叉编译

否。

## 14. 本地自测结果

已执行：

```text
python -m py_compile demo_backend/server.py
```

结果：通过。

已临时启动：

```text
python demo_backend/server.py --host 127.0.0.1 --port 8790
```

检查：

```text
GET /api/state
GET /api/auto/state
POST /api/auto/start
```

结果：

```text
GET /api/state -> phase=IDLE
GET /api/auto/state -> mode=auto_observe_v1_6, phase=IDLE
POST /api/auto/start with no agent -> {"ok": false, "error": "agent_not_connected"}
```

本轮未连接眼镜，未执行真机 capture，未调用 ADB。

## 15. 真机验收步骤

后续真机验收目标：

```text
1. 启动 8790 后端。
2. 启动 glasses_sdk_agentd 并连接 ws://<Windows_IP>:8790/agent。
3. 打开 http://127.0.0.1:8790/。
4. 点击一次“开始自动厨房 Demo”。
5. 确认连续 capture 至少 5 张。
6. 确认千问至少调用 2 次。
7. 确认 HUD/TTS 至少自动播报 2 次。
8. 确认至少产生 1 次步骤完成判断。
9. 如能自动推进，确认 auto_transition 记录。
10. 如不能自动推进，使用页面“强制下一步”，确认 manual_override 记录。
11. 最后 DEMO_DONE。
12. 检查 demo_runs/<run_id>/summary.md 是否包含 V1.6 字段。
```

