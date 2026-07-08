# SCREEN_VIDEO_DEMO_UX_OPTIMIZATION_REPORT

## 1. 当前结论

当前 screen_video_test 链路基本跑通，但交互方式不适合作为产品 demo。

现在的问题不是模型、TTS、HUD 单点能力，而是用户流程太重：用户看一步视频，就要回网页点一次拍照识别，再切回视频，再按眼镜键。这比手机还麻烦，不符合 AI 眼镜的产品价值。

正确方向应该是：

```text
用户只启动一次 demo
-> 用户全程戴眼镜看视频或真实做菜
-> 后端自动循环采集/识别/播报
-> 用户只用眼镜上的按键或触摸做少量确认
-> 不再频繁回电脑网页操作
```

## 2. 当前流程为什么不合理

当前流程类似：

```text
网页点击拍照识别
-> 切到视频全屏
-> 戴眼镜看视频
-> 等识别
-> 切回网页看结果
-> 眼镜 HUD/TTS
-> 按眼镜实体键
-> 再切回网页点下一次识别
```

这有三个问题：

1. 用户注意力被网页、视频、眼镜三边撕裂。
2. 做饭时手可能湿、忙、烫，不可能频繁回电脑点按钮。
3. 眼镜本应减少操作负担，现在反而增加操作负担。

## 3. 建议的新 demo 主流程

建议改成“一次启动 + 眼镜端确认 + 后端自动循环”。

### 推荐 V1.5 流程：不改 agentd，先改 8790 后端即可

```text
1. 用户在 8791 点击一次“开始连续视频 Demo”
2. 用户切到第一视角做菜视频并全屏
3. 8790 自动循环：
   - capture
   - 调千问识别当前视频步骤
   - 生成 HUD/TTS
   - 发到真实眼镜
   - WAIT_BUTTON 等用户眼镜按键确认
4. 用户按眼镜实体键后，8790 自动进入下一轮 capture
5. 重复 3-5 次后，用户长按/网页结束/达到步骤上限，保存 summary
```

这个版本不需要每一步回网页点按钮。

现有 agentd 已经支持：

```text
CAPTURE
DISPLAY
SPEAK
WAIT_BUTTON -> BUTTON_OK
DEMO_DONE
```

所以 V1.5 可以主要改 8790 和 8791，不需要先开虚拟机重新编译。

### 推荐 V2 流程：改 agentd，真正眼镜触摸主导

```text
单击触摸：采集当前画面并识别
双击触摸：确认当前步骤，进入下一步
长按触摸：重复上一条 TTS
三击触摸：结束 demo，保存 summary
```

这个版本需要眼镜端 agentd 能持续监听触摸/按键事件，并主动上报：

```json
{"type":"TOUCH_SINGLE"}
{"type":"TOUCH_DOUBLE"}
{"type":"TOUCH_LONG"}
{"type":"TOUCH_TRIPLE"}
```

当前本地 agentd 源码只能在收到 `WAIT_BUTTON` 后监听 `/dev/input/event1`，然后返回统一的：

```json
{"type":"BUTTON_OK"}
```

它不能区分单击、双击、三击、长按，也不能在没有服务器命令时主动上报触摸事件。

因此 V2 需要：

```text
开 CentOS/SDK 虚拟机
修改 glasses_sdk_agentd.c
交叉编译 ARM 32-bit ELF
adb push 到 /userdata/glasses_agent/glasses_sdk_agentd
真机测试触摸事件
```

## 4. TTS/backlog 功能应该怎么变成有用功能

当前 TTS/backlog 按钮只是“手动点一下播一句”，这只能证明 TTS 通了，不能算产品能力。

它们应该变成自动触发规则。

### 开机语音

可以保留固定播报：

```text
AI 眼镜厨房助手已启动
```

但不要放“网络连接正常”，因为现场可能不希望强调联网。

实现方式分两档：

- 不改 agentd：8790 收到 `WS_CONNECTED` 后自动发一次开机 TTS。
- 改 agentd：agentd 启动后自己调用 SDK TTS 播报，不依赖 8790。

如果要“眼镜以后开机就播”，更接近第二种，需要改 agentd 或系统启动脚本。

### 盐在左边

不应该是固定按钮。

应该在以下条件同时满足时自动触发：

```text
当前步骤需要加盐
模型没有在画面里看到盐
厨房地图或默认规则知道盐在左边
```

然后自动播：

```text
盐不在当前画面里，请往左手边调料区看。
```

### 安全提醒

也不应该固定成“可能糊锅”按钮。

应该由模型/规则判断：

```text
锅底变干
颜色变深
长时间没有翻炒
大火持续过久
烟雾/焦化迹象
```

然后动态生成 TTS：

```text
锅底有变干迹象，先翻炒一下，必要时把火调小。
```

也就是说 safety TTS 应该由画面和时间触发，不是人手点按钮触发。

## 5. 是否需要开虚拟机

### 暂时不需要虚拟机的部分

这些可以直接在 Windows 当前工程改：

```text
8790 连续循环 demo
8791 页面简化
screen_video_test prompt
模型输出 detected_step / evidence / risk
自动触发盐提示
自动触发安全提醒
summary 字段
WS_CONNECTED 后自动开机 TTS
```

### 需要虚拟机的部分

这些需要 CentOS SDK 虚拟机：

```text
眼镜触摸单击/双击/三击/长按识别
agentd 主动上报触摸事件
agentd 开机自动 TTS
agentd 本地保存更多状态
重新交叉编译 glasses_sdk_agentd
重新 push 到眼镜
```

## 6. 推荐下一步实现顺序

### P0：先做 V1.5 连续视频 Demo

目标：

```text
只点一次开始
之后不回网页
8790 自动 capture -> 识别 -> HUD/TTS -> WAIT_BUTTON -> 下一轮
```

这能立刻解决“每一步都回电脑点按钮”的问题。

### P1：把 TTS/backlog 变成自动规则

目标：

```text
需要盐但看不到盐 -> 自动播盐在左边
识别到糊锅风险 -> 自动播安全提醒
WS_CONNECTED 或 demo_start -> 自动播开机语音
```

### P2：改 agentd 支持触摸手势

目标：

```text
单击 capture
双击 next
长按 repeat
三击 end
```

这一步再开虚拟机编译。

## 7. 验收口径

V1.5 通过标准：

```text
用户只在网页点击一次开始
视频全屏播放
眼镜真实拍照
模型识别 screen_video
HUD/TTS 真实到眼镜
用户按眼镜键后自动进入下一轮
至少连续跑 3 轮
summary 保存 screen_video_test
```

V2 通过标准：

```text
用户不需要网页
眼镜触摸单击触发采集
双击推进
长按重复 TTS
三击结束
```

## 8. 当前建议

不要马上做复杂厨房实地 demo。先做 V1.5，让办公室视频 demo 的体验顺起来。

也不要继续堆网页按钮。按钮越多，越不像眼镜产品。

下一步应该让 Codex 修改 8790：

```text
实现 continuous_screen_video_demo_loop
```

并让 8791 只保留一个主按钮：

```text
开始连续视频 Demo
```

这样才像一个可演示的 AI 眼镜产品。
