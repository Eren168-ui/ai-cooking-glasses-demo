# CONTROL_CONSOLE_INVENTORY_REPORT

## 1. 当前一句话结论

当前 8790 默认页面是 `li/demo_backend/static/index.html`；用户截图中认可的“AI 眼镜视频真机测试台 / 8791”页面不在当前 `li` 项目内，而在同级项目 `C:\Users\Lenovo\Documents\Codex\2026-06-26\aiglass-web-console-v0\static\index.html`，它才是最接近昨天那版功能完整控制台的 canonical 候选。

本轮只做扫描和报告，没有删除文件，没有修改默认入口，没有恢复页面，也没有改 agentd / launcher / HUD / recipe_steps。

## 2. 当前 8790 默认打开的是哪个页面

当前监听：

- URL: `http://127.0.0.1:8790/`
- 进程: `D:\Anaconda\python.exe demo_backend/server.py --host 0.0.0.0 --port 8790`
- 当前端口实测: `0.0.0.0:8790` 正在监听，PID `26072`
- 当前 8791 端口实测: 未监听
- 默认路由: `demo_backend/server.py:index()` -> `web.FileResponse(STATIC_DIR / "index.html")`
- 实际文件: `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\static\index.html`

8790 路由确认：

- `/` -> `demo_backend/static/index.html`
- `/agent` -> websocket agent
- `/api/state`
- `/api/start`
- `/api/confirm_recognition`
- `/api/checks`
- `/api/finalize`
- `/api/tts`
- `/api/capture`
- `/api/auto/start`
- `/api/auto/stop`
- `/api/auto/pause`
- `/api/auto/resume`
- `/api/auto/force_next`
- `/api/auto/force_prev`
- `/api/auto/reset`
- `/api/auto/repeat_tts`
- `/api/auto/state`
- `/demo_runs/`
- `/static/`

未发现 8790 有 `/console`、`/control`、`/demo`、`/auto`、`/debug`、`/screen` 这些独立 HTML 路由。

## 3. 所有控制台候选页面清单

| 编号 | 页面路径 | 访问 URL | 来源 | 是否当前默认 | 功能完整度 | 备注 |
|---|---|---|---|---|---|---|
| C1 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\aiglass-web-console-v0\static\index.html` | `http://127.0.0.1:8791/` | 昨天功能完整控制台 / 独立 8791 项目 | 否 | 高 | 截图中的深色“AI 眼镜视频真机测试台”；默认 target 是 8790 |
| C2 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\demo_backend\static\index.html` | `http://127.0.0.1:8790/` | 当前 demo_backend | 是 | 中 | 现在 8790 默认页；不是截图中的 8791 深色页 |
| C3 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\releases\v1_6_video_demo_working_20260708_001541\demo_backend\static\index.html` | 静态备份，无直接服务 | 昨天 baseline | 否 | 中 | 与 C2 当前恢复版 hash 一致 |
| C4 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\releases\pre_ai_gated_fix_20260708_184712\index.html` | 静态备份，无直接服务 | AI-gated 修改前备份 | 否 | 中 | 与 C2 / C3 hash 一致 |
| C5 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\backups\v1_6_step_skip_hud_fix_20260707_222257\demo_backend\static\index.html` | 静态备份，无直接服务 | 历史备份 | 否 | 中 | 与 C2 / C3 hash 一致 |
| C6 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\sdk_test_console\static\index.html` | 若启动 `sdk_test_console/app.py` 则 `http://127.0.0.1:8791/` | 后来覆盖/另写的 8791 SDK Test Console | 否 | 中 | 不是截图里的好页面；有 ADB / TTS / HUD / 拍照 / 8790 proxy |
| C7 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\backups\v1_6_8791_console_20260707_211109\sdk_test_console\static\index.html` | 静态备份，无直接服务 | 8791 SDK Test Console 备份 | 否 | 低-中 | 更早的 SDK Test Console |
| C8 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\backups\v1_6_auto_observe_20260707_202006\demo_backend\static\index.html` | 静态备份，无直接服务 | 更早 auto observe 备份 | 否 | 低 | 只有基础按钮，没有完整自动 Demo 控制 |
| C9 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\third_party\ai-cooking-glasses-reusable-assets\src_reference\web_console_v0\static\index.html` | third_party 参考服务 | 历史资产仓库 | 否 | 中 | 参考版 Web Console V0，不是当前 8790/8791 主入口 |
| C10 | `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\releases\console_before_restore_20260708_191009\index.html` | 静态备份，无直接服务 | 后来新增/修改过的页面备份 | 否 | 中 | AI-gated 修正时临时加字段的页面备份，不建议作为最终 canonical |

## 4. 每个页面的访问 URL

- C1: `http://127.0.0.1:8791/`，需要在 `aiglass-web-console-v0` 下启动 `server.py`。
- C2: `http://127.0.0.1:8790/`，当前正在运行。
- C3-C5/C7-C8/C10: 备份文件，不建议直接作为服务入口。
- C6: `http://127.0.0.1:8791/`，需要在 `li\sdk_test_console` 下启动 `app.py`；会和 C1 抢 8791。
- C9: third_party 参考服务，需要单独启动对应 server。

## 5. 每个页面的功能对比

| 页面编号 | agent | step | capture | AI response | decision | HUD | TTS | events | start/pause | manual capture | HUD test | 风险 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 有，显示 8790 agent 状态 | 有，12 步厨房流程 | 有，真实 capture 区 | 有，模型状态/置信度/错误 | 部分，有硬件事件与真实后端状态，但还未直接显示新 `STEP_DECISION` | 有 | 有 | 有 | 有开始/流程/保存，偏硬件验收 | 有真实拍照入口 | 有 TTS/HUD 类真实链路入口 | 推荐保留；后续需要整合 AI-gated 字段 |
| C2 | 有 | 有 | 有 | 有 Qwen calls / events | 旧 UI 不完整显示 AI-gated decision 字段 | 有 | 有 | 有 | 有 start/pause/resume/force/repeat/stop | 通过自动流程 capture | 无独立 HUD test | 当前默认但不是用户认可的 8791 页面 |
| C3 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | baseline 备份，不要删 |
| C4 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | AI-gated 修改前备份，不要删 |
| C5 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 同 C2 | 历史备份，不要先删 |
| C6 | ADB device 状态，不是 8790 agent 为主 | 有 8790 proxy step | 有 ADB 拍照和 8790 capture | 有 last_qwen_result | 旧版不直接显示 `decision_source/stay/advance` | 有 display_probe | 有 TTS | 有 log / autoLog | 有 auto start/pause/reset | 有 ADB capture | 有 HUD 显示 AI OK | 不是截图好页面，可能是后续覆盖版本 |
| C7 | ADB device 状态 | 弱 | 有 | 弱 | 无 | 有 | 有 | 有 | 无完整 V1.6 自动流程 | 有 | 有 | 旧 SDK 测试页，不建议 canonical |
| C8 | 弱 | 基础 step | 有 | 基础 | 无 | 有 | 有 | 有 | 无完整自动控制 | 弱 | 无 | 功能太旧 |
| C9 | 有基础状态 | 有 | 有 replay/sample | 有基础识别 | 无 AI-gated 字段 | 有 | 有 | 有 | 有基础流程 | 有 replay | 弱 | third_party 参考，不建议直接作为主入口 |
| C10 | 有 | 有 next step | 有 | 有 latest AI result | 有 decision source / decision / reason | 有 | 有 | 有 | 有 | 通过自动流程 capture | 无独立 HUD test | 后来临时新增页面，不是用户认可的视觉框架 |

## 6. 哪个页面最接近昨天功能完整控制台

最接近昨天功能完整控制台的是 C1：

`C:\Users\Lenovo\Documents\Codex\2026-06-26\aiglass-web-console-v0\static\index.html`

证据：

- 用户截图地址栏为 `http://127.0.0.1:8791/`。
- 文件内标题为 `AI 眼镜视频真机测试台`。
- eyebrow 为 `AI Glass Kitchen Hardware Video Test V0`。
- 页面含 `网页结果不算硬件结果`。
- 页面含 `一键倒计时自动拍照识别`。
- 与用户截图文字一致。
- 服务默认端口 `DEFAULT_CONSOLE_PORT = 8791`。
- 真实后端目标 `DEFAULT_TARGET = "http://127.0.0.1:8790"`。
- 当前未启动 8791；如果要恢复截图页面，应启动 C1，而不是启动 `li\sdk_test_console` 的 C6。

当前没有发现 C1 在 `li` 项目内的副本，所以后续如果统一入口，需要从这个同级项目复制/迁移，而不是让后续线程重新写。

## 7. 哪些页面是后来新增的简化页

- C6: `li\sdk_test_console\static\index.html`，是后来的 8791 SDK Test Console，不是截图中的页面。
- C10: `li\releases\console_before_restore_20260708_191009\index.html`，是后来临时加 AI-gated 字段的页面备份，不是用户认可的页面。
- C8/C7 是更早或较简化版本。

## 8. 哪些页面存在 timer-only / transcript-only 风险

页面本身不直接执行 timer-only 步骤推进；真正风险在 8790 后端旧逻辑中：

- 旧 `server.py` 曾存在 `timeline_target_index(elapsed_seconds)`。
- 旧 `maybe_timeline_transition(elapsed_seconds)` 曾基于 `start_sec/end_sec` 调用 `enter_auto_step(next_index, reason="timeline_assisted")`。
- 当前 8790 后端已改为 timer hint-only：`TIMER_HINT_ONLY` + `STEP_DECISION stay`，不再自动推进。

页面风险标记：

- C2/C3/C4/C5: UI 上没有充分显示 AI-gated 决策字段，可能让验收者误以为仍是 timeline 播放，不建议最终单独保留。
- C6/C7: 有手动 `force_next` / ADB 测试入口，必须标明它们是测试/人工，不是 AI 自动推进。
- C1: 不依赖 timer-only 推进作为页面逻辑，但需要整合当前 8790 的 AI-gated `STEP_DECISION` 展示，才能作为最终 canonical。

## 9. 推荐保留的 canonical 控制台候选

推荐 canonical 候选：C1。

理由：

- 与用户截图一致；
- 面向验收的说明更完整；
- 明确区分 8791 页面和 8790 真实眼镜后端；
- 明确写了“网页结果不算硬件结果”；
- 有视频真机测试、硬件事件、保存证据、HUD/TTS/实体键/DEMO_DONE 检查；
- 适合整合当前 AI-gated 后端字段。

建议后续统一方式：

- 8790 保留为真实后端和 agentd 连接端口；
- 8791 保留为唯一可视化控制台；
- 将当前 8790 AI-gated 状态字段整合进 C1 页面；
- 不再使用 C6 / C10 作为主入口。

## 10. 暂时不建议删除的文件

先不要删：

- C1：用户认可的页面。
- C2：当前 8790 默认入口，后端仍在用。
- C3/C4/C5：baseline / 修复前 / 历史备份，用于回滚和比对。
- C6：后续可能提取 ADB/TTS/HUD/拍照测试 API，但不建议作为主 UI。
- C10：保留到用户确认，里面有 AI-gated 展示字段，可作为整合参考。

## 11. 等待用户确认后再删除 / 重定向的文件

等待确认后可执行的动作：

1. 把 C1 复制/迁移进 `li` 项目，作为 `8791` canonical 控制台。
2. 把 C10 中的 AI-gated decision 字段整合到 C1 页面。
3. 启动并固定 8791 服务为 C1。
4. 让 8790 继续只做真实后端，不再承担验收 UI。
5. 把 C6/C7/C8/C9/C10 移到 archive 或删除，但必须等用户确认。

本轮没有执行这些动作。

## 12. 下一步怎么把入口统一成一个

推荐下一步：

1. 确认最终保留 C1：`aiglass-web-console-v0` 深色“AI 眼镜视频真机测试台”。
2. 在 C1 上补充当前 8790 AI-gated 字段：
   - `last_step_decision`
   - `decision_source`
   - `decision`
   - `decision_reason`
   - `confidence`
   - `timer_hint_only`
   - `ai_backend_available`
   - `STEP_DECISION` events
3. 固定运行：
   - `8790`: `li/demo_backend/server.py`
   - `8791`: `aiglass-web-console-v0/server.py --mode hardware_video --target http://127.0.0.1:8790`
4. 最后再按用户确认归档或删除其他控制台。

## 13. 2026-07-08 收口更新

用户确认：后来重写的控制台功能可以吸收，但最终必须保留截图里的深色 8791 控制台，不要后续换线程又换控制台。

已执行：

- 在 `C:\Users\Lenovo\Documents\Codex\2026-06-26\aiglass-web-console-v0\CANONICAL_CONSOLE.md` 写明 canonical 控制台。
- 在 `C:\Users\Lenovo\Documents\Codex\2026-06-26\li\CONTROL_CONSOLE_CANONICAL.md` 写明 8790/8791 分工。
- 将旧 `li\sdk_test_console` 封存到 `li\archived_control_consoles\sdk_test_console_archived_20260708_1924`，避免它继续抢 8791。
- 在深色 8791 页面整合 AI-gated 状态展示，包括 `decision_source`、`decision`、`reason`、`confidence`、`timer_hint_only` 和 `STEP_DECISION`。

仍保留：

- `releases/` 和 `backups/` 中的历史页面，作为回滚证据暂不删除。

## 附：git 状态

- `li` 目录存在 `.git` 文件夹，但 `git status` 报 `fatal: not a git repository`，不可用。
- `aiglass-web-console-v0` 是可用 git 仓库，最近提交包含 `Add hardware video testing console`。
