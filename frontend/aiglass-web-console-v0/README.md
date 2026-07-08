# AI 眼镜厨房助手 Web 控制台 V0

这是一个独立的 AI 眼镜做菜演示台，用于给队友、老师和评委展示“眼镜做菜助手”到底想解决什么问题。

一句话：眼镜看到用户正在做哪一步，然后把下一步、火候、时间和安全提醒告诉用户。

当前重点测试方式是“戴眼镜看第一人称做菜视频”。电脑或平板播放公开视频素材，用户戴着眼镜看屏幕；眼镜把看到的画面传给真实后端，后端判断步骤，再把 HUD 字幕、TTS 播报、实体键推进和 DEMO_DONE 反馈到眼镜硬件上。

这不是最终真实厨房验收。它只是在不方便现场做饭时，用视频代替厨房现场，先验证眼镜硬件链路和 AI 判断链路。

当前默认菜品仍是番茄炒蛋。页面会展示完整 12 步流程：准备食材、清洗番茄、切番茄、打鸡蛋、热锅倒油、炒鸡蛋、盛出鸡蛋、下番茄翻炒、加盐调味、倒回鸡蛋、翻炒收汁、出锅装盘。

页面里有三种演示方式：

- 离线演示：不接真机，先让老师看懂完整流程。
- 素材演示：上传图片或使用样例图，模拟眼镜看到的画面。
- 视频真机测试：播放第一人称做菜视频，戴眼镜看屏幕，必须记录真实 HUD/TTS/实体键/DEMO_DONE。
- 真机演示：队友先启动真实眼镜后端，再由本页面连接展示。

它不是眼镜端代码，不替换现有 `demo_backend`，不修改 SDK / agentd / CentOS / ADB 内容。

## 端口边界

- `8790`: 保留给队友现有真实眼镜后端 `demo_backend/server.py`。
- `8791`: 本项目 Web 控制台默认端口，用于播放视频、查看状态和保存证据。
- 不要让眼镜 `agentd` 连接 `8791`。
- 眼镜 `agentd` 未来应连接 `ws://<Windows_IP>:8790/agent`。

## 功能

- `offline`: 离线流程演示，不依赖真机后端。
- `replay`: 图片回放模式，可加载 `replay_samples` 或上传本地图片。
- `hardware_video`: 视频真机测试模式。播放或记录做菜视频素材，并逐项记录眼镜真实画面、真实回传、HUD、TTS、实体键和 DEMO_DONE。
- `proxy`: 代理到现有真机后端 `http://127.0.0.1:8790`，如果 API 不存在会明确返回 adapter 错误。
- 事件时间线、12 步厨房流程、manual_confirm、模拟 `BUTTON_OK`、硬件事件、`DEMO_DONE`、summary 保存。
- `demo_runs/<run_id>/summary.md` 和 `summary.json` 证据包展示。

## 视频真机测试流程

1. 队友先启动真实眼镜后端，默认端口 `8790`。
2. 启动本控制台，默认端口 `8791`。
3. 页面选择“视频真机测试”。
4. 找一段第一人称或接近第一人称的做菜视频，要求尽量：
   - 无字幕。
   - 无明显水印。
   - 不频繁跳步骤。
   - 锅、手、食材动作清楚。
5. 在控制台记录视频链接，或加载本地视频文件播放。
6. 用户戴眼镜看电脑/平板播放的视频。
7. 后端必须拿到眼镜看到的真实画面，而不是网页直接上传的图片。
8. 眼镜必须实际显示 HUD 字幕、播报 TTS，并能用实体键推进。
9. 控制台逐项记录 6 个硬件证据：
   - 后端收到眼镜真实画面。
   - 图片/视频帧通过真实链路回传。
   - 眼镜 HUD 字幕显示。
   - 眼镜 TTS 播报。
   - 实体键参与推进。
   - 真实链路收到 DEMO_DONE。
10. 保存 summary。

只有 6 个硬件证据都完成，summary 才会写：

```text
hardware_status=hardware_video_interaction_verified
final_conclusion=REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING
```

这句话的意思是：戴眼镜看视频时，硬件交互链路通过；仍不等于真实厨房做菜已经验收。

## 推荐找视频的网站

这些网站适合找无水印或授权清楚的 cooking stock video。不要把第三方视频文件直接提交进 GitHub；建议只记录链接，或队友本地下载后测试。

- Mixkit cooking videos: https://mixkit.co/free-stock-video/cooking/
- Mixkit pan example: https://mixkit.co/free-stock-video/cook-preparing-something-in-a-pan-43059/
- Mixkit frying pan example: https://mixkit.co/free-stock-video/expert-cook-frying-something-in-a-pan-43060/
- Pexels cooking videos: https://www.pexels.com/search/videos/cooking/
- Pixabay cooking videos: https://pixabay.com/videos/search/cooking/

## Mac 运行

```bash
cd aiglass-web-console-v0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
```

访问：

```text
http://127.0.0.1:8791/
```

也可以运行：

```bash
./scripts/start_mac.sh
```

## Windows 运行

```powershell
cd aiglass-web-console-v0
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
```

访问：

```text
http://127.0.0.1:8791/
```

也可以运行：

```powershell
.\scripts\start_windows.ps1
```

或双击 / 运行：

```bat
scripts\start_offline_windows.bat
```

## Proxy 到真机后端

队友先启动原来的真机后端：

```powershell
python demo_backend\server.py --host 0.0.0.0 --port 8790
```

然后启动本控制台：

```powershell
python server.py --mode proxy --target http://127.0.0.1:8790 --port 8791
```

视频真机测试可以这样启动：

```powershell
python server.py --mode hardware_video --target http://127.0.0.1:8790 --port 8791
```

页面访问：

```text
http://127.0.0.1:8791/
```

如果目标后端没有对应 API，本控制台会返回：

```json
{
  "ok": false,
  "error": "target_api_not_available",
  "message": "当前真机后端没有这个 API，需要后续做 adapter"
}
```

不会假装成功。

## 上传 GitHub

```bash
git init
git add .
git commit -m "Add AI glass kitchen web console v0"
git branch -M main
git remote add origin <repo-url>
git push -u origin main
```

`.gitignore` 已排除 `.venv/`、缓存、`config.json`、`.env` 和 `demo_runs/*` 运行产物，只保留 `demo_runs/.gitkeep`。

## 队友 clone 使用

```powershell
git clone <repo-url>
cd aiglass-web-console-v0
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
```

## 什么时候不能写真机成功

以下情况都不能写真机成功结论：

- 只跑了 `offline` 模式。
- 只跑了 `replay` 图片回放。
- 只是在电脑上播放或分析视频，但没有眼镜 HUD/TTS/实体键证据。
- 只连接了 proxy，但没有真实眼镜人工验收。
- 没有确认眼镜实际拍照、HUD、TTS、实体键和 `DEMO_DONE`。
- 使用了模拟 `BUTTON_OK` 或人工确认替代自动识别。

当前 V0 保存 summary 时会写：

```text
not_real_glasses_demo=true
hardware_status=offline
final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE
```

proxy 模式未完成真实验收时也不会写真机成功结论。
