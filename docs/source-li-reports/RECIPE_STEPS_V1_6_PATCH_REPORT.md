# RECIPE_STEPS_V1_6_PATCH_REPORT

## 1. 步骤生成结果

根据用户提供的小高姐番茄炒蛋逐字稿，本轮生成 12 个细分步骤：

1. 准备食材
2. 挑选西红柿
3. 西红柿分两份
4. 葱分两份
5. 打三个鸡蛋
6. 蛋液加盐打散
7. 热锅热油
8. 嫩炒鸡蛋
9. 盛出鸡蛋
10. 炒碎番茄酱
11. 鸡蛋吸番茄汁
12. 加入大块番茄出锅

## 2. recipe_steps.json 路径

```text
demo_backend/recipe_steps/demo_recipe_steps.json
```

每一步包含：

```text
step_id
order
title
goal
visual_cues
transition_criteria
hud_hint
tts_hint
```

## 3. 修改文件

```text
demo_backend/recipe_steps/demo_recipe_steps.json
demo_backend/server.py
sdk_test_console/app.py
sdk_test_console/static/index.html
sdk_test_console/static/app.js
reports/RECIPE_STEPS_V1_6_PATCH_REPORT.md
```

未修改：

```text
work/glasses_sdk_agentd/glasses_sdk_agentd.c
agentd 协议
SDK
虚拟机
交叉编译
```

## 4. 后端如何加载步骤

8790 V1.6 自动观察后端现在优先加载：

```text
demo_backend/recipe_steps/demo_recipe_steps.json
```

如果文件不存在或解析失败，再回退到内置番茄炒蛋兜底步骤。

`/api/auto/state` 会返回：

```text
recipe_source
recipe_steps_count
current_step
current_step_id
current_step_title
```

summary.md 新增/保留：

```text
recipe_source
recipe_steps_count
current_step_id
final_step_id
manual_override_events
possible_previous_step
possible_mismatch
low_confidence_hold
```

## 5. 如何避免退回第一步

状态机现在按当前步骤 index 判断：

```text
低置信度 -> 保持当前步骤，记录 low_confidence_hold
AI 判断前一步 -> 保持当前步骤，记录 possible_previous_step
AI 判断未知或远距离步骤 -> 保持当前步骤，记录 possible_mismatch
只有连续达标完成当前步骤或连续判断进入下一步 -> 才推进到 N+1
只有用户点击重置 Demo -> 才回到第一步
```

不会因为 AI 不确定或识别失败自动回到第一步。

## 6. Web 控制台新增展示

8791 SDK Test Console 的 V1.6 面板新增：

```text
recipe_source
步骤总数
当前第几步 / 总步数
当前步骤 title
当前步骤 goal
当前步骤 visual_cues
当前步骤 transition_criteria
低置信度保持当前步骤
possible_mismatch
强制上一步
重置 Demo
```

8791 通过代理调用 8790：

```text
/api/auto/start
/api/auto/stop
/api/auto/pause
/api/auto/resume
/api/auto/force_next
/api/auto/force_prev
/api/auto/reset
/api/auto/repeat_tts
/api/auto/state
```

## 7. 自测结果

已通过：

```text
python -m json.tool demo_backend/recipe_steps/demo_recipe_steps.json
python -m py_compile demo_backend/server.py sdk_test_console/app.py
```

8791 代理状态检查：

```text
proxy_ok=True
recipe_steps_count=12
recipe_source=demo_backend/recipe_steps/demo_recipe_steps.json
current_step=准备食材
```

状态机模拟检查：

```text
低置信度 -> current_step_index 保持 5
前一步判断 -> current_step_index 保持 5，记录 possible_previous_step
未知步骤 -> current_step_index 保持 5，记录 possible_mismatch
```

## 8. 还需要真机确认什么

```text
1. 用 8791 页面点击开始自动厨房 Demo。
2. 确认 12 步步骤信息显示正确。
3. 播放实际番茄炒蛋教程视频，观察 AI 是否保持当前步骤而非回退。
4. 确认低置信度时页面显示 low_confidence_hold。
5. 确认强制下一步、强制上一步、重置 Demo 写入 summary。
6. 确认最终 DEMO_DONE 后 summary 包含 recipe_source 和 recipe_steps_count。
```

