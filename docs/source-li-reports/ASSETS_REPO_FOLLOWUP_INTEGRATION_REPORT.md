# ASSETS_REPO_FOLLOWUP_INTEGRATION_REPORT

## 1. 当前一句话结论

历史资产仓库已确认存在且已更新，adapter 离线运行成功，9-step assets recipe 已同步为非默认文件；当前 12-step 视频 Demo 默认流程保持不变，HUD 问号本轮暂停。

## 2. baseline 是否存在

存在。

- `releases/v1_6_video_demo_working_20260708_001541/`
- `releases/v1_6_video_demo_working_20260708_001541.zip`

结论：baseline 已封存，可回滚。本轮未覆盖 releases 内文件。

## 3. GitHub 历史资产仓库状态

- Local path: `third_party/ai-cooking-glasses-reusable-assets/`
- GitHub: `https://github.com/Eren168-ui/ai-cooking-glasses-reusable-assets`
- `git pull` result: already up to date.
- Latest local commit observed: `550638f record github push result`

## 4. adapter 运行结果

运行成功。

Command:

```bash
python third_party/ai-cooking-glasses-reusable-assets/adapter/convert_glasses_steps_to_recipe_steps.py --input third_party/ai-cooking-glasses-reusable-assets/examples/recipe_assets/glasses_recipe_steps.json --output third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

Output:

- Converted 9 steps.
- Generated `third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json`.
- Copied to non-default `demo_backend/recipe_steps/demo_recipe_steps_assets.json`.

No API, no real-device operation, no video transcription.

## 5. 当前 recipe_steps 与 assets recipe_steps 对比

| Check | Current default | Assets copy | Third-party output |
|---|---:|---:|---:|
| File | `demo_backend/recipe_steps/demo_recipe_steps.json` | `demo_backend/recipe_steps/demo_recipe_steps_assets.json` | `third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json` |
| Step count | 12 | 9 | 9 |
| `hud_hint` | yes | yes | yes |
| `tts_hint` | yes | yes | yes |
| `visual_cues` | yes | yes | yes |
| `transition_criteria` | yes | yes | yes |
| `time_range` | no | no | no |
| `start_sec` / `end_sec` | yes | no | no |

The original source file `examples/recipe_assets/glasses_recipe_steps.json` contains `time_range`, but the adapter output does not currently preserve `time_range` or emit `start_sec` / `end_sec`.

Which fits yesterday's working video demo better: current default 12-step `demo_recipe_steps.json`, because it is the sealed working baseline and includes timing fields.

Recommendation: keep default unchanged.

## 6. 本轮是否修改当前 demo_backend

Yes, but only in the low-risk non-default asset file:

- Updated `demo_backend/recipe_steps/demo_recipe_steps_assets.json` from adapter output.

Not modified:

- `demo_backend/server.py`
- `demo_backend/recipe_steps/demo_recipe_steps.json`
- Web control console logic
- video progression logic

## 7. 是否影响昨天已跑通视频 Demo

No expected impact.

Reason: the runtime default recipe file remains `demo_backend/recipe_steps/demo_recipe_steps.json`; this round did not switch to the assets recipe and did not edit backend flow code.

## 8. 已低风险接入的内容

- Confirmed baseline release artifacts.
- Confirmed and updated the history assets repository.
- Ran the adapter offline.
- Refreshed `third_party/.../output/demo_recipe_steps.json`.
- Refreshed non-default `demo_backend/recipe_steps/demo_recipe_steps_assets.json`.
- Added `docs/ASSETS_REPO_REUSE_NOTES.md`.
- Added this follow-up report.

## 9. 仅作为参考的历史资产

- `src_reference/web_console_v0/server.py`: events, summary, and API reference.
- `src_reference/web_console_v0/video_demo_flow.py`: video-demo boundary and button-contract reference.
- `src_reference/web_console_v0/backlog_features.py`: future step-status and safety-reminder reference.
- `src_reference/web_console_v0/tts_voice.py`: future TTS/HUD wording reference after HUD is separately handled.
- `examples/demo_runs/20260702_172935/events.jsonl`: run event schema reference.
- `examples/demo_runs/20260702_172935/summary.md`: summary template reference.

## 10. 暂时不要接入的内容

- HUD `??` fix.
- `zh_font.h`.
- `agentd`.
- Cross-compilation.
- `adb push`.
- Whisper / ffmpeg / full video transcription.
- Bilibili / Xiaohongshu / Douyin downloaders.
- Real Qwen API.
- APP / BLE / SPP / device-control chains.
- Rewriting backend or Web console.
- Switching assets recipe to default.

## 11. HUD 为什么本轮暂停

HUD `??` has already taken several fix attempts and may involve font coverage, `zh_font.h`, DISPLAY protocol behavior, encoding, or the cross-compiled `agentd` artifact. Continuing to patch HUD inside this follow-up risks disturbing the sealed working video Demo. It should be handled as a separate team-reviewed task.

## 12. 后续建议

1. Keep the sealed V1.6 video demo baseline as the runnable baseline.
2. Keep the default recipe source as `current`.
3. Do not switch `demo_recipe_steps_assets.json` into the default path until the 9-step flow and missing timing fields are reviewed.
4. Use historical event/summary assets as references for reporting and PPT storytelling.
5. Reopen HUD separately with an agreed `zh_font.h` / DISPLAY / cross-compile / device-test plan.
