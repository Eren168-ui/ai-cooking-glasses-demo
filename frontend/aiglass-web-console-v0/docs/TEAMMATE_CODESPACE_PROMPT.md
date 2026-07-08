# 给队友 Codespace / Codex 使用的提示词

下面这段可以直接复制到队友的 Codespace Codex 里使用。

```text
你现在要把新的 AI 眼镜厨房助手 Web 控制台代码拉到当前 Codespace，并用它覆盖之前那个用于 SDK 功能测试的旧前端页面。

GitHub 仓库：
https://github.com/Eren168-ui/aiglass-web-console-v0

目标：
1. 先 clone 这个新仓库到临时目录。
2. 找到当前项目里旧的 Web 前端页面目录，常见可能是：
   - apps/web-console-v0/
   - static/
   - web/
   - frontend/
   - demo_backend/static/
3. 覆盖前必须先备份旧前端目录，备份名带时间戳，例如 old_frontend_backup_YYYYMMDD_HHMMSS。
4. 不要改 SDK、agentd、WebSocket 协议、眼镜端代码、真实后端逻辑。
5. 如果当前项目已经有 apps/web-console-v0/，优先用新仓库整体替换这个目录。
6. 如果当前项目只有 static/ 前端目录，只替换 index.html、app.js、style.css 这些前端资源。
7. 保留真实硬件后端端口 8790；新的 Web 控制台默认跑在 8791。不要让眼镜 agentd 去连 8791，眼镜仍然应该连真实后端 8790。
8. 这版重点测试方式是“视频真机测试”：电脑或平板播放第一人称做菜视频，用户戴眼镜看屏幕，眼镜把看到的画面传到 8790，最终必须在眼镜上看到 HUD、听到 TTS、用实体键推进，并收到 DEMO_DONE。
9. 替换后运行最小验证：
   - python -m venv .venv
   - source .venv/bin/activate 或 Windows 用 .venv\Scripts\activate
   - pip install -r requirements.txt
   - python -m unittest discover -s tests -p "test*.py"
   - python server.py --mode hardware_video --host 0.0.0.0 --port 8791
10. 在浏览器打开 8791 端口，确认能看到 AI 眼镜视频真机测试台。
11. 最后输出：
   - 实际 clone 到哪里
   - 旧前端备份到哪里
   - 覆盖了哪些文件
   - 测试是否通过
   - 8791 页面是否能打开
   - 如果要接真实硬件，下一步应该如何连接 8790 后端

注意：
- 这个 Web 控制台是给老师、队友和演示使用的控制台，不是眼镜端。
- 8790 是真实眼镜后端/agentd 链路预留端口。
- 8791 是这个 Web 控制台端口。
- 视频只是厨房现场替代物；网页分析视频不算眼镜成功。
- 离线演示、素材演示、只播放视频都不能说成真机成功。
- 戴眼镜看视频的测试通过，也只能说“视频真机交互通过”，不能说真实厨房做菜已经验收。
- 真机成功必须以眼镜实际拍照/画面回传、HUD、TTS、实体键和 DEMO_DONE 证据为准。
```
