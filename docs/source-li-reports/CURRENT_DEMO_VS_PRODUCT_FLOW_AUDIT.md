# CURRENT_DEMO_VS_PRODUCT_FLOW_AUDIT

## 1. 当前一句话结论

当前 V1.6 已经覆盖“固定 12-step 菜谱 + screen video 第一视角模拟 + 眼镜 agent WebSocket + HUD/TTS 提示 + run summary”的演示闭环，但它不是完整产品流程：教程导入、平台链接解析、视频转菜谱、用户个性化换算、真实连续 AR 空间定位和完整异常纠正仍未进入主流程。

## 2. 当前 V1.6 已实现范围

当前真实实现更接近 `screen_video_demo` / `auto_observe_v1_6`：

- 默认菜谱来自 `demo_backend/recipe_steps/demo_recipe_steps.json`，共 12 步。
- 每步包含 `title`、`goal`、`visual_cues`、`transition_criteria`、`hud_hint`、`tts_hint`、`start_sec`、`end_sec`。
- 后端可通过 `/agent` WebSocket 连接眼镜 agent，并发送 `DISPLAY`、`SPEAK`、`WAIT_BUTTON`、`CAPTURE`、`DEMO_DONE`。
- Web 控制台和 API 支持启动、暂停、继续、强制前后步、重复 TTS、查看 `/api/auto/state`。
- 自动观察链路支持 capture loop、frame buffer、change score、timeline-assisted 推进、Qwen-VL 分析入口和 run summary。
- 当前默认仍是保守 12-step 视频 Demo；`demo_recipe_steps_assets.json` 是 9-step 历史资产输出，暂不切默认。

当前 V1.6 不是：

- 完整教程导入产品。
- 平台链接解析产品。
- Whisper / ffmpeg 视频转菜谱链路。
- 真实连续 AR 空间定位。
- 完整 APP / BLE / SPP 产品链路。
- HUD 问号修复任务。

## 3. 完整产品流程图

本报告把用户提供的 Mermaid 总图作为完整产品愿景图来审计。它覆盖从“用户想跟做一道菜”到“导入教程/菜谱、结构化菜谱、用户确认参数、现场识别、安全检查、步骤匹配、眼镜提示、异常纠正、循环做菜”的完整闭环。

该图不是当前 V1.6 必须全部实现的清单，而是用来判断：

- 当前 Demo 覆盖了哪些最小闭环。
- 哪些能力只有历史资产或文档参考。
- 哪些内容适合 PPT / 答辩叙事。
- 哪些能力初赛前不建议继续扩张。

## 4. 流程图节点覆盖度总表

| Mermaid 节点 | 功能说明 | 当前 V1.6 是否实现 | 当前文件依据 | 历史资产是否有参考 | 建议 |
|---|---|---|---|---|---|
| A-B | 用户想跟做一道菜，导入教程或菜谱 | 部分实现 | 固定 12-step `demo_recipe_steps.json` | 有 README / integration docs | PPT 讲成目标入口；当前 Demo 只演示固定菜 |
| C-C1 | 菜谱文本输入 | 未实现 | 当前 Web 控制台无文本导入主流程 | `src_reference/recipe_pipeline/recipe_ai.py` 可参考 | 初赛后做 |
| C-C2 | 视频文案 / 字幕粘贴 | 未实现 | 当前无字幕导入 API | `transcript_segments.json`、parser 参考 | 初赛后做 |
| C-C3 | 上传本地教程视频 | 未实现 | 当前不接上传教程视频 | 历史有 frame/timeline 输出样例 | 初赛前不建议做 |
| C-C4-F6 | B站/小红书/抖音链接解析 | 未实现 | 当前无下载器/解析器 | 文档只提后续方向 | 初赛前不建议做 |
| D1-D2-H | Qwen 文本模型解析菜谱并生成结构化菜谱 | 仅历史资产有 | 当前默认菜谱为静态 JSON | `recipe_ai.py`、`detailed_recipe_steps.json` | PPT 可讲历史链路，主流程不接 |
| E1-E8 | 视频抽帧、去重、Qwen-VL 逐帧识别、生成视频步骤时间线 | 仅历史资产有 | V1.6 有现场 capture frame，不做教程视频转菜谱 | `frame_manifest.json`、`frame_analysis.json`、`multimodal_timeline.json` | 初赛后做完整链路 |
| F1-F4 | 平台 URL 规范化与工具检测 | 未实现 | 当前无相关代码 | 仅文档方向 | 不建议现在做 |
| I-J | 展示初版结构化菜谱并让用户确认 | 部分实现 | Web 控制台展示固定步骤状态 | assets docs 可参考 | 初赛前可只展示当前 12 步 |
| J1-J4 | 人数、口味、忌口、新手程度 | 未实现 | 当前无参数化菜谱换算 | 历史资产未完整接入 | 初赛后做 |
| K-L1 | 换算用量并生成带定量提示步骤表 | 部分实现 | 当前步骤有 goal/hud/tts，但非用户参数换算 | `detailed_recipe_steps.json` 可参考 | PPT 讲设计，Demo 不扩张 |
| M | 用户确认步骤并开始做菜 | 已实现 | Web 控制台 API、`/api/auto/start` | Web console 参考 | 保持现状 |
| N-N2 | 选择现场识别方式：图片/短视频 | 部分实现 | 当前通过眼镜 `CAPTURE` 获取帧；不是用户上传图片/短视频 | Web console / events 样例 | Demo 中说“第一视角视频模拟” |
| O1-O2 | Qwen-VL 图片识别食材、锅具、动作、状态、步骤 | 部分实现 | `analyze_capture_with_aliyun`、`analyze_auto_capture_with_aliyun` | `frame_analysis.json` 可参考 | 没 API key 时不要声称识别成功 |
| P1-P4 | 短视频抽帧并推断当前步骤 | 部分实现 | V1.6 capture loop + frame buffer + change score；不是上传短视频分析 | 历史视频时间线资产 | 当前只讲现场帧循环 |
| Q | 得到当前做菜状态 | 部分实现 | `last_qwen_result`、`current_step_id`、manual fallback | backlog step_status 参考 | 需要真实运行证据时再验收 |
| R-R2 | 画面质量和安全风险检查 | 部分实现 | Prompt 要求 risk_level/risk_type；summary 计数 safety_alert | `backlog_features.py` 有 safety_guard | 初赛前可补展示文案，不改核心 |
| S-T | 不安全或画面不清时提示调整 | 部分实现 | Qwen 结果可触发 `risk` HUD/TTS；无完整用户纠错 UI | backlog safety 文案 | 只作为演示点，不扩张 |
| U-V | 当前步骤规则匹配 expected vs detected | 已实现 | `transition_criteria`、`maybe_auto_transition`、timeline-assisted/no-skip | `glasses_recipe_steps.json`、adapter | 这是当前 Demo 核心卖点 |
| W-W7 | 生成眼镜端提示：当前步、下一步、用量、火候、倒计时、异常、语音 | 部分实现 | 当前主要是 HUD/TTS；用量/火候/倒计时未完整产品化 | `tts_voice.py`、`backlog_features.py` | HUD 问号暂停，TTS 可讲 |
| X-N | 用户继续做菜并循环识别 | 已实现 | auto observe loop、capture interval、manual force next/prev | Web console 参考 | 保持 12-step 演示 |
| Y-Z3 | 不匹配/低置信度/跳步时异常提醒和用户纠正 | 部分实现 | 有 low confidence、skip blocked、manual override counters/API | `backlog_features.py` recover/session ideas | 初赛前只保留手动 override |
| AA | 系统更新当前步骤或修正判断 | 部分实现 | force next/prev/reset、manual_override_events | Web console 参考 | 保持保守，不做复杂自由纠错 |
| BOUNDARY | 当前能力边界说明 | 部分实现 | reports、summary 都强调不自动声称真机成功 | assets docs 也强调边界 | PPT 必须诚实说明 |

## 5. 当前 Demo 与完整产品的差距

主要差距有五类：

1. 输入侧差距：完整产品支持文本、字幕、视频、平台链接；当前 V1.6 只使用固定 12-step 菜谱，不做通用导入。
2. 菜谱生成差距：完整产品会从教程生成结构化菜谱；当前是人工准备好的静态 JSON。
3. 个性化差距：完整产品会按人数、口味、忌口、新手程度换算；当前没有参数化换算。
4. 现场理解差距：当前有第一视角帧识别和步骤推进入口，但仍是 screen video demo 优先，不是完整真实厨房连续理解产品。
5. 交互闭环差距：当前有 HUD/TTS、手动前后步、summary；完整产品还需要稳定 HUD 字体、异常纠错、APP/设备链路和真实连续验收。

## 6. 历史资产可支撑的能力

历史资产可支撑 PPT / 答辩叙事：

- 已有教程文档/视频分析到结构化步骤的历史链路：`examples/recipe_assets/*`。
- 已有 `glasses_recipe_steps.json` 和 adapter，可转换成当前 demo 风格 recipe steps。
- 已有 `events.jsonl` / `summary.md` 样例，可说明 demo run history 设计。
- 已有 Web console 参考代码，可说明后端/API/事件记录思路。
- 已有 `backlog_features.py` 的 `safety_guard` / `step_status` 思路，可说明安全提醒和步骤状态判断方向。
- 已有 `tts_voice.py` 文案预设，可说明 HUD/TTS 提示体系雏形。

但这些资产当前只是保守接入或参考，不能包装成 V1.6 主流程已完整实现。

## 7. 初赛前建议补的 3 个点

1. 补一页“能力边界”说明：明确当前是 screen video / first-person demo，不是完整平台导入产品。
2. 补一页“12-step 状态机”展示：展示当前 `demo_recipe_steps.json`、timeline-assisted 推进、HUD/TTS、summary 的闭环。
3. 补一页“历史资产如何扩展到完整产品”：展示 assets repo、adapter、events/summary、safety_guard 思路，但强调暂不切默认。

## 8. 初赛后再做的能力

- 教程文本/字幕导入。
- 本地教程视频上传、抽帧、去重、转结构化菜谱。
- 平台链接解析。
- 用户人数/口味/忌口/新手程度换算。
- 完整安全风险模型和异常纠错 UI。
- APP / BLE / SPP / 更完整设备控制。
- 真实连续 AR 空间定位和真实厨房长时间验收。

## 9. 不建议现在做的能力

- HUD `??` 硬修。
- `zh_font.h` 修改。
- `agentd` 修改或重写。
- 交叉编译和 `adb push`。
- 切换 assets 9-step recipe 为默认。
- 覆盖 `demo_recipe_steps.json`。
- 接 Whisper / ffmpeg。
- 接平台下载器。
- 调用真实 Qwen API 来扩张新链路。
- 重写 `server.py` 或 Web 控制台。

## 10. 对 PPT / 答辩叙述的建议

建议叙事方式：

1. “我们已经跑通了最小可演示闭环”：固定番茄炒蛋 12 步、第一视角视频模拟、眼镜 agent、HUD/TTS、状态推进、summary。
2. “完整产品蓝图已经拆清楚”：教程导入、结构化菜谱、参数换算、现场识别、安全检查、异常纠正。
3. “历史资产证明方向可延展”：已有 recipe assets、adapter、事件样例、summary 样例、Web console 参考、safety/step_status 思路。
4. “当前版本选择保守”：初赛前保护可运行 Demo，不把未验收链路塞进主流程。

不建议说法：

- 不要说已支持 B站/小红书/抖音全链路解析。
- 不要说已支持完整视频自动转菜谱。
- 不要说已完成真实连续 AR 空间定位。
- 不要说 HUD 问号已经修好。
- 不要把历史资产说成当前主流程默认能力。

## 11. 本轮是否修改主流程

否。

本轮只新增审计报告：

- `reports/CURRENT_DEMO_VS_PRODUCT_FLOW_AUDIT.md`

未修改：

- `demo_backend/server.py`
- `demo_backend/static/`
- `demo_backend/recipe_steps/demo_recipe_steps.json`
- `demo_backend/recipe_steps/demo_recipe_steps_assets.json`
- `agentd`
- `zh_font.h`
- releases baseline
