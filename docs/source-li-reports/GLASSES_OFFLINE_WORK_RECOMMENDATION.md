# GLASSES_OFFLINE_WORK_RECOMMENDATION

## 1. 当前一句话结论

眼镜不可用期间，项目不必完全停摆，但只能做部分工作：可以安全推进文档收口、工程冻结、Runbook、回归清单、汇报材料和低风险后端说明；必须暂停 ADB、agentd 真机启动、HUD/TTS/camera/button/WebSocket 真机链路等所有依赖眼镜的验证，不能判定新的 `MANUAL_DEMO_OK`。

当前判断：只能做部分工作。

原因：
- 当前真机疑似充电口、供电或 USB 问题，无法进行 ADB、HUD、TTS、camera、button、agentd 连接等真实验证。
- 现有工程已经有 V2 agentd、Windows `demo_backend`、Web 控制台、WebSocket binary 图片回传、`manual_confirm` 证据包等主线材料，可以做只读盘点和低风险收口。
- 任何需要眼镜实时响应的任务，现在做不了；任何改 agentd、改协议、改按键逻辑的工作，都可能破坏已经跑通过的主链路。

## 2. 本轮检查了哪些项目文件

本轮只读检查了以下路径：

| 路径 | 状态 | 备注 |
| --- | --- | --- |
| `C:\Users\Lenovo\Documents\Codex\2026-06-26\li` | 存在 | 当前 Windows 工程目录 |
| `reports/CURRENT_PROGRESS_HANDOFF_REPORT.md` | 存在 | 当前进度交接报告，含历史验收和风险说明 |
| `reports/GLASSES_SDK_AGENTD_V2_REPORT.md` | 存在 | V2 agentd 报告，部分端口仍是历史 `8788` |
| `docs/ADB_FREE_DEMO_RUNTIME_PLAN.md` | 存在 | ADB-free 运行计划，部分内容仍是历史临时 server |
| `demo_backend/server.py` | 存在 | 当前正式后端，默认 `0.0.0.0:8790` |
| `demo_backend/static/index.html` | 存在 | 当前 Web 控制台 |
| `demo_backend/README.md` | 存在 | 后端启动说明 |
| `demo_backend/demo_runs/20260630_164151/` | 存在 | 最新一次 run，记录 `agent not connected` |
| `demo_backend/demo_runs/20260630_135220/` | 存在 | 之前较完整证据包，含 `summary.md` 和 `capture_step1.jpg` |
| `work/glasses_sdk_agentd/` | 存在 | 当前 Windows 侧 agentd 源码和构建产物目录 |
| `.git` | 存在但不可用 | `git status` 返回 `fatal: not a git repository`，无法用 git 判断变更 |

## 3. 当前真实项目状态

当前最新有效 agentd：
- Windows 侧源码目录：`work/glasses_sdk_agentd/`
- 关键文件：`glasses_sdk_agentd.c`、`Makefile`、`README.md`、`zh_font.h`
- 已有本地构建产物：`work/glasses_sdk_agentd/glasses_sdk_agentd`
- 眼镜端安装路径按既有流程为：`/userdata/glasses_agent/glasses_sdk_agentd`
- 历史报告确认过 ARM 32-bit ELF，但本轮没有重新编译、没有重新 file、没有 push、没有真机验证。

当前 `demo_backend`：
- 已存在：`demo_backend/server.py`
- 默认监听：`0.0.0.0:8790`
- Web 控制台：`demo_backend/static/index.html`
- 浏览器入口：`http://127.0.0.1:8790/`
- agentd 连接格式：`ws://<Windows_IP>:8790/agent`
- `server.py` 中存在 WebSocket binary 图片接收、`manual_confirm`、`summary.md` 写入、人工验收勾选逻辑。

当前 `demo_runs`：
- 最新目录：`demo_backend/demo_runs/20260630_164151/`
- 最新事件：`START_KITCHEN_DEMO` 后立即 `ERROR: agent not connected`
- 说明：这次不能算成功 run，符合当前眼镜不可用或 agentd 未连接的状态。
- 之前较完整目录：`demo_backend/demo_runs/20260630_135220/`
- 其中有：`capture_step1.jpg`、`events.jsonl`、`run.log`、`summary.md`
- 该 run 的 summary 写过 `MANUAL_DEMO_OK`，但这是历史人工验收记录，不代表当前眼镜返修前还能复现。

当前识别状态：
- 当前未接入自动视觉识别。
- 当前识别模式应标记为 `vision_mode=manual_confirm`。
- `manual_confirm` 不是自动识别成功，不能写成 AI 已自动判断。

当前端口状态：
- 当前正式主入口应是 `8790`。
- `8788` / `8787` 出现在 V2 早期报告、README 或临时验收材料中，应视为历史材料或需要后续文档清理。
- 眼镜不可用期间，不建议为了清理端口去改协议或改主链路。

当前曾经跑通过的真机能力：
- V2 agentd 常驻设计和 WebSocket 连接曾经验收过。
- 曾经验证过 ADB kill-server 后仍收到 `DEMO_DONE`。
- 曾经有 WebSocket binary 图片回传并保存 `capture_step1.jpg`。
- 曾经有中文 HUD、中文 TTS、实体键推进的人工确认。
- 曾经有一次较完整的 `summary.md`。

当前必须等眼镜回来才能复测的能力：
- ADB 连接。
- agentd 是否仍在眼镜端存在并可启动。
- 眼镜是否能充电、开机、联网。
- WebSocket 是否能重新 `WS_CONNECTED`。
- HUD/TTS/camera/button 是否还能按当前固件表现稳定工作。
- 拔线后是否仍 ADB-free 运行。
- 三步厨房最小闭环是否能重新到 `DEMO_DONE`。

## 4. 眼镜不可用期间必须暂停的工作

| 工作 | 是否必须等眼镜 | 原因 | 当前建议 |
| --- | --- | --- | --- |
| ADB 连接 | 是 | 眼镜不可用时无法确认 USB/ADB 设备状态 | 暂停，不围绕 ADB 安排主线任务 |
| agentd 真机启动 | 是 | 需要眼镜开机、可执行、可联网 | 暂停 |
| camera 真机拍照 | 是 | 必须调用眼镜相机 SDK | 暂停 |
| WebSocket 真机连接 | 是 | 必须由眼镜端 agentd 主动连 Windows | 暂停真机验证，只能保留文档 |
| HUD 真机显示 | 是 | 必须看到眼镜屏幕 | 暂停 |
| TTS 真机播报 | 是 | 必须听到眼镜播报，且可能依赖网络和语音服务 | 暂停 |
| 实体键 `/dev/input/event1` | 是 | 必须按真实眼镜按键观察事件 | 暂停，禁止改按键逻辑 |
| capture binary 真机回传 | 是 | 必须由眼镜拍照后通过 WebSocket 发二进制图片 | 暂停 |
| `adb kill-server` 后验证 | 是 | 必须 agentd 已在眼镜上运行 | 暂停 |
| `MANUAL_DEMO_OK` 现场验收 | 是 | 必须人工戴眼镜完整跑完 | 暂停，不能新判定 OK |

## 5. 眼镜不可用期间可以安全推进的工作

| 工作 | 是否可以现在做 | 是否需要改代码 | 风险 | 推荐优先级 |
| --- | --- | --- | --- | --- |
| 工程快照备份 | 可以 | 不需要 | 低，注意不要覆盖证据包 | P0 |
| 当前进度交接报告 | 可以 | 不需要代码 | 低 | P0 |
| 返修后回归清单 | 可以 | 不需要 | 低 | P0 |
| 现场 Runbook | 可以 | 不需要代码 | 低 | P0 |
| demo_backend 启动说明 | 可以 | 可先只改文档 | 低 | P1 |
| Windows IP 检查脚本 | 可以，但本轮不做 | 需要新增脚本 | 中，可能引入新文件和维护成本 | P1 |
| 启动脚本 | 可以，但本轮不做 | 需要新增脚本 | 中，需避免错误端口 | P1 |
| 证据包 summary 模板 | 可以 | 可能只需文档 | 低 | P1 |
| manual_confirm 说明 | 可以 | 不需要代码 | 低 | P1 |
| 旧端口文档清理 | 可以，但要谨慎 | 可能改文档 | 中，容易误删历史验收信息 | P2 |
| 前端控制台小修 | 技术上可以，但不建议本阶段做 | 需要改代码 | 中，眼镜不可用无法端到端验证 | P2 |
| vision API 接口预研 | 可以做文档级预研 | 不需要接入代码 | 中，不能算真机能力 | P2 |
| 云端 API 预研 | 可以做文档级预研 | 不需要接入代码 | 中，容易偏离最小闭环 | P2 |
| 模型配置预研 | 可以做离线调研 | 不需要主链路代码 | 中 | P3 |
| PPT / 汇报材料 | 可以 | 不需要代码 | 低 | P1 |
| 演示脚本 | 可以 | 不需要代码 | 低 | P1 |

## 6. 现在做了容易白费或高风险的工作

| 工作 | 为什么可能白费 | 是否依赖眼镜回来确认 | 是否会破坏主链路 | 最低风险做法 |
| --- | --- | --- | --- | --- |
| 新写 APP | 当前主线已经是 agentd + demo_backend，换路线会分叉 | 是 | 高 | 只写需求草案，不写代码 |
| 新写 `vision_service` | 当前还没有稳定真机图片样本闭环，接口边界未冻结 | 部分依赖 | 中到高 | 只做 API 选型表和输入输出草图 |
| 接复杂云端 API | 没有眼镜真实图片回归，接了也不能证明现场可用 | 部分依赖 | 中 | 用历史图片或手机图片做离线试验，不接入主链路 |
| 大模型微调 | 当前瓶颈不是模型能力，而是真机链路和人工验收 | 是 | 中 | 暂不做，只整理样本需求 |
| 重构 demo_backend | 当前后端已能保存证据包，重构会制造返工 | 是 | 高 | 禁止；只写待办 |
| 重构 WebSocket 协议 | agentd 和后端已按当前协议跑通过，改协议风险最大 | 是 | 高 | 禁止 |
| 重写 agentd | 眼镜不可用无法验证 SDK 调用，极易破坏 V2 | 是 | 高 | 禁止 |
| 重写按键逻辑 | `/dev/input/event1` 是当前型号实测兜底方案 | 是 | 高 | 禁止 |
| UI 美化 | 不解决当前硬件不可用问题，且可能影响控制台 | 否 | 中 | 延后到主链路稳定后 |
| mock demo | 容易误导为真机能力，和当前目标冲突 | 否 | 中 | 禁止把 mock 当验收；最多用于汇报图示并明确标注 |
| 树莓派支线 | 当前主链路是 Windows 后端 + 眼镜 agentd | 是 | 中 | 暂停 |
| SPP / BLE / record audio | 已明确不是当前 demo 主线 | 是 | 中 | 不投入 |

## 7. Windows / CentOS / ADB / 云端模型之间的关系

### Windows 能做什么

Windows 当前负责：
- 运行 `demo_backend/server.py`。
- 提供 Web 控制台。
- 监听 `0.0.0.0:8790`，等待眼镜 agentd 通过 WebSocket 连接。
- 保存 `demo_backend/demo_runs/<run_id>/` 证据包。
- 写入 `summary.md`。
- 准备 Runbook、PPT、脚本、回归清单。

眼镜不可用期间，Windows 可以做低风险文档和启动说明收口，也可以检查后端源码已有能力；但不应该把没有眼镜的本地页面测试写成真机 demo 成功。

### CentOS 能做什么

CentOS 当前主要用于 SDK 工程和交叉编译：
- 可以只读核对 SDK 目录和已有源码。
- 可以准备返修后编译检查清单。
- 如无明确需要，不建议改 `glasses_sdk_agentd.c`。
- 眼镜不可用时，即使编译成功也不能证明真机可用。

### ADB 能做什么

眼镜不可用期间，ADB 基本不能作为主线任务安排。

眼镜回来后，ADB 只允许用于：
- 安装。
- 首次启动 agentd。
- 调试日志。
- 崩溃后重启。

ADB 不应作为：
- 每一步 speak。
- 每一步 display。
- 每一步 capture。
- 每一步 wait_button。
- demo 主流程推进。

### 云端 API / 模型能做什么

可以离线做：
- 视觉 API 选型。
- 请求格式、费用、延迟、隐私风险对比。
- 用历史 `capture_step1.jpg` 或手机图片做离线识别试验。
- 设计将来从 `manual_confirm` 切到 `vision_api` 的接口草图。

必须依赖眼镜真实图片的部分：
- 判断现场画面质量是否够模型识别。
- 判断眼镜拍照角度、曝光、清晰度是否稳定。
- 判断 WebSocket binary 回传后的图片是否满足识别输入。
- 判断端到端延迟是否能接受。

手机图片或历史 capture 图片可以用于 API 预研，但不能算真机 demo。当前不建议微调大模型；当前最小可用方案仍应是 `manual_confirm`，等眼镜回来完成稳定闭环后，再考虑视觉 API。

## 8. 是否建议现在做 APP

不建议。

理由：
- 当前已经有 V2 `glasses_sdk_agentd` 和 Windows `demo_backend` 主线。
- 当前硬件不可用，任何新 APP 都无法真机验证。
- 新 APP 会把工程分叉，容易掩盖现有主链路问题。
- 当前最该保住的是已经跑通过的 ADB-free agentd + WebSocket + manual_confirm 闭环。

如果一定要做，只能先写“需求和接口草案”，不能动主链路代码，不能替换 agentd。

## 9. 是否建议现在接云端 API 或微调模型

当前不建议接入主链路，也不建议微调模型。

保守建议：
- P0：保持 `manual_confirm`，等眼镜回来先完成三步厨房闭环。
- P1：可以做云端视觉 API 的离线预研，不接入 `demo_backend` 主流程。
- P2：可以用历史图片或手机图片测试 API 返回格式，但必须标注“非真机 demo”。
- 不建议微调：当前样本不足，真实眼镜图片不足，且主链路回归尚未完成。

当前最小可用方案：`manual_confirm`。

后续可选升级：在不改 WebSocket 和 agentd 的前提下，把 Windows 后端的识别阶段从人工按钮替换为视觉 API；但这个动作必须等真机回归和证据包稳定后再做。

## 10. 最短安全工作计划

| 时间 | 任务 | 交付物 | 是否需要眼镜 | 风险 |
| --- | --- | --- | --- | --- |
| 第 1 天上午 | 冻结当前主线说明，标记有效文件、历史端口、当前端口 | 交接报告、文件清单 | 否 | 低 |
| 第 1 天下午 | 写返修后回归 Runbook 和现场验收清单 | `FIELD_DEMO_RUNBOOK` 草案或待办清单 | 否 | 低 |
| 第 2 天上午 | 整理启动命令、Windows IP 获取方式、后端监听要求 | 启动步骤文档 | 否 | 低 |
| 第 2 天下午 | 准备 PPT/演示口播脚本，明确哪些是历史证据、哪些待复测 | 汇报材料 | 否 | 低 |

这 1-2 天内不建议做：
- 不改 agentd 主链路。
- 不改 WebSocket 协议。
- 不做新抽象框架。
- 不做大型新功能。
- 不制造返工风险。

## 11. 眼镜回来后的第一轮回归测试清单

| 步骤 | 通过标准 | 失败处理方向 |
| --- | --- | --- |
| 1. 能否充电 | 插电后有稳定充电表现 | 继续硬件排查，不进入软件测试 |
| 2. 能否开机 | 眼镜能正常启动 | 记录现象，交硬件或固件排查 |
| 3. Windows 是否识别 USB | Windows 设备管理或 ADB 侧有设备迹象 | 换线、换口、查驱动 |
| 4. `adb devices -l` | 能看到 device，不是 offline/unauthorized | 处理授权、线材、驱动 |
| 5. 眼镜是否连 Wi-Fi | 与 Windows 在同一网络，能访问后端 IP | 重新配网 |
| 6. agentd 是否存在 | `/userdata/glasses_agent/glasses_sdk_agentd` 存在 | 如缺失再 push |
| 7. 是否需要重新 push | 文件缺失或版本不对才 push | 不盲目覆盖 |
| 8. 后端是否监听 `0.0.0.0:8790` | Windows 后端对局域网可达 | 检查端口、防火墙、启动参数 |
| 9. agentd 是否 `WS_CONNECTED` | 后端状态显示 connected 或日志有连接事件 | 检查 Windows IP、端口、Wi-Fi |
| 10. capture 是否成功 | 眼镜产生真实拍照事件 | 查 camera SDK、权限、存储 |
| 11. 图片是否 WebSocket binary 回传 | `capture_step1.jpg` 保存到 demo_runs | 查 binary frame、后端保存逻辑 |
| 12. HUD 中文是否显示 | 人工戴眼镜看到中文 | 查 `zh_font.h` 和显示调用 |
| 13. TTS 中文是否播报 | 人工听到中文播报 | 查网络、语音服务、TTS SDK |
| 14. 实体键是否一按一步 | 每按一次只推进一步，无连跳、无无反应 | 重新确认 `/dev/input/event1` |
| 15. 三步厨房 demo 是否 `DEMO_DONE` | Step 1 -> Step 2 -> Step 3 -> DEMO_DONE | 查状态机、按键、agentd 日志 |
| 16. 是否生成 `summary.md` | 当前 run 目录有 summary | 查 finalize/summary 写入 |
| 17. 是否可以判 `MANUAL_DEMO_OK` | 所有人工勾选为 true 且 `DEMO_DONE` 收到 | 未满足则只能写 `MANUAL_DEMO_PARTIAL` |

## 12. 推荐下一步给 Codex 的任务边界

建议下一次给 Codex 的任务只做以下之一：

1. 只读整理返修后回归 Runbook。
2. 只读整理现场演示口播和 PPT 素材。
3. 在不动 agentd 和 WebSocket 协议的前提下，补充启动说明。
4. 眼镜回来后，按回归清单逐步验证，不跳步，不直接改代码。

推荐任务边界示例：

```text
只读检查当前工程，生成返修后第一轮回归 Runbook。
不要改代码，不要编译，不要启动真机流程。
```

眼镜回来后的任务边界示例：

```text
按 GLASSES_OFFLINE_WORK_RECOMMENDATION 的回归清单，从充电、开机、ADB、Wi-Fi、agentd、WebSocket、capture、HUD、TTS、button 到 DEMO_DONE 逐项验证。
只在定位到明确问题后再提出最小修复。
```

## 13. 明确禁止事项

当前明确禁止：
- 修改 `work/glasses_sdk_agentd/glasses_sdk_agentd.c`。
- 修改 `/dev/input/event1` 按键逻辑。
- 修改 WebSocket 协议。
- 重构 `demo_backend/server.py`。
- 把 `manual_confirm` 写成自动识别。
- 把历史 `MANUAL_DEMO_OK` 写成当前眼镜不可用状态下的新验收。
- 编译 agentd。
- push 到眼镜。
- 调用 ADB。
- 启动需要真机的流程。
- 做 SPP / BLE / record audio。
- 做树莓派支线。
- 做 mock demo 并当作真机 demo。
- 做 UI 美化掩盖主链路状态。
- 接复杂云端 API 到主链路。
- 微调大模型。

## 14. 仍需人工确认的问题

1. 眼镜返修后，充电口和供电问题是否彻底解决。
2. 返修后眼镜固件是否变化；如果变化，`/dev/input/event1` 是否仍然是左侧实体键。
3. 眼镜端 `/userdata/glasses_agent/glasses_sdk_agentd` 是否仍存在。
4. 是否需要重新 push 当前 agentd。
5. 现场 Wi-Fi 下 Windows IP 是否稳定。
6. Windows 防火墙是否允许 `8790` 局域网访问。
7. TTS 是否仍需要联网或语音服务登录态。
8. HUD 中文在现场光线下是否可读。
9. 真实番茄和鸡蛋画面是否能通过眼镜拍清楚。
10. 完整三步厨房 demo 是否能重新生成新的 `summary.md`。
11. 新的完整 run 是否能判定 `MANUAL_DEMO_OK`。
12. 是否需要在真机回归后再补 `FIELD_DEMO_RUNBOOK.md`、`INPUT_EVENT1_BUTTON_NOTE.md` 和启动脚本。
