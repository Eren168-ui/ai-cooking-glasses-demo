# ASSETS_REPO_REUSE_NOTES

## 1. 历史资产仓库路径

- Local path: `third_party/ai-cooking-glasses-reusable-assets/`
- GitHub: `https://github.com/Eren168-ui/ai-cooking-glasses-reusable-assets`
- Current local status checked by `git pull`: already up to date.

This repository is a reusable asset/reference repository. It is not the current real-device demo mainline and should not replace the working V1.6 video demo baseline by default.

## 2. Adapter 使用方式

Run from the current project root:

```bash
python third_party/ai-cooking-glasses-reusable-assets/adapter/convert_glasses_steps_to_recipe_steps.py --input third_party/ai-cooking-glasses-reusable-assets/examples/recipe_assets/glasses_recipe_steps.json --output third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

Then copy the generated output only to the non-default assets file:

```bash
copy third_party\ai-cooking-glasses-reusable-assets\output\demo_recipe_steps.json demo_backend\recipe_steps\demo_recipe_steps_assets.json
```

Do not overwrite `demo_backend/recipe_steps/demo_recipe_steps.json` unless the team explicitly decides to switch recipe source later.

## 3. Current Steps vs Assets Steps

| Item | Current default | Assets output |
|---|---:|---:|
| File | `demo_backend/recipe_steps/demo_recipe_steps.json` | `demo_backend/recipe_steps/demo_recipe_steps_assets.json` |
| Step count | 12 | 9 |
| `hud_hint` | yes | yes |
| `tts_hint` | yes | yes |
| `visual_cues` | yes | yes |
| `transition_criteria` | yes | yes |
| `start_sec` / `end_sec` | yes | no |
| Fits sealed video demo baseline | yes | not yet confirmed |

Conclusion: keep the current default 12-step recipe unchanged. The assets version is useful as a reusable reference and non-default candidate, but should not be switched into the main demo flow yet.

## 4. Assets That Can Be Reused With Low Risk

- `adapter/convert_glasses_steps_to_recipe_steps.py`: safe offline conversion, no API call, no video transcription.
- `examples/recipe_assets/glasses_recipe_steps.json`: source input for the adapter.
- `output/demo_recipe_steps.json`: generated adapter output.
- `demo_backend/recipe_steps/demo_recipe_steps_assets.json`: non-default local copy for comparison and future review.
- `examples/demo_runs/20260702_172935/events.jsonl`: event-schema reference only.
- `examples/demo_runs/20260702_172935/summary.md`: summary-format reference only.
- Repository docs such as `ASSET_MANIFEST.md`, `TEAMMATE_INTEGRATION_GUIDE.md`, and `NEXT_STEPS_AFTER_VIDEO_DEMO.md`: useful onboarding material.

## 5. Assets To Treat As Reference Only For Now

- `src_reference/web_console_v0/server.py`: reference for events, summary, and API shape; do not merge wholesale.
- `src_reference/web_console_v0/video_demo_flow.py`: reference for video-demo boundary language and button contract.
- `src_reference/web_console_v0/backlog_features.py`: reference for future step status and safety reminders.
- `src_reference/web_console_v0/tts_voice.py`: reference for TTS/HUD wording after the HUD display issue is handled.

## 6. Assets Not To Integrate In This Round

- Any HUD question-mark fix.
- `zh_font.h` changes.
- `agentd` changes.
- Cross-compilation.
- `adb push`.
- Whisper, ffmpeg, or full video transcription chains.
- Bilibili, Xiaohongshu, Douyin, or other downloader chains.
- Real Qwen API calls.
- APP / BLE / SPP / device-control chains.
- Rewriting `server.py` or the Web control console.
- Switching `demo_recipe_steps_assets.json` to the default recipe file.

## 7. Why HUD Is Not Being Fixed Now

HUD `??` is paused because it may involve the device display font, `zh_font.h`, DISPLAY protocol behavior, encoding, or a cross-compiled `agentd` binary. The working video demo should stay protected, and HUD should be handled as a separate team-reviewed task.

## 8. Suggested Next Steps

1. Keep the sealed V1.6 video demo baseline as the runnable reference.
2. Keep `recipe_source_mode` effectively as `current`; do not auto-switch to assets.
3. Review the 9-step assets recipe with the team and decide whether it needs timing fields before any future switch.
4. Use the historical `events.jsonl` and `summary.md` as schema references only.
5. Reopen HUD separately after the team agrees on the `zh_font.h` / DISPLAY / compile-test path.
