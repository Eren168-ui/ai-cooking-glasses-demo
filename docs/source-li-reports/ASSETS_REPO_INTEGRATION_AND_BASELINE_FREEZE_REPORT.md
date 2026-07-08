# ASSETS_REPO_INTEGRATION_AND_BASELINE_FREEZE_REPORT

## 1. Baseline Freeze

Current working V1.6 video demo baseline was frozen at:

```text
releases/v1_6_video_demo_working_20260708_001541/
```

Baseline zip:

```text
releases/v1_6_video_demo_working_20260708_001541.zip
```

The release contains:

```text
demo_backend/server.py
demo_backend/README.md
demo_backend/static/
demo_backend/recipe_steps/
demo_backend/demo_runs/20260707_234403/
reports/*V1_6*
BASELINE_STATUS.md
```

This is the current rollback point for the working video demo. Later asset integration should not overwrite it.

## 2. Git Status

The current project directory is not a usable git repository:

```text
fatal: not a git repository
```

No commit or tag was created. The baseline zip is the rollback artifact.

## 3. Asset Repo

Cloned repository:

```text
third_party/ai-cooking-glasses-reusable-assets/
```

Source:

```text
https://github.com/Eren168-ui/ai-cooking-glasses-reusable-assets
```

## 4. Adapter

Adapter command:

```text
python third_party/ai-cooking-glasses-reusable-assets/adapter/convert_glasses_steps_to_recipe_steps.py --input third_party/ai-cooking-glasses-reusable-assets/examples/recipe_assets/glasses_recipe_steps.json --output third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

Result:

```text
Converted 9 steps -> third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

Adapter output:

```text
third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

## 5. Recipe Comparison

Current recipe:

```text
demo_backend/recipe_steps/demo_recipe_steps.json
```

Asset generated recipe:

```text
third_party/ai-cooking-glasses-reusable-assets/output/demo_recipe_steps.json
```

Comparison:

| Item | Current | Assets |
| --- | ---: | ---: |
| Step count | 12 | 9 |
| visual_cues | 12/12 | 9/9 |
| transition_criteria | 12/12 | 9/9 |
| time fields | 12/12 | 0/9 |
| Transcript fit for today's video | Better | Weaker |
| HUD/TTS fit for today's video | Better for current flow | Useful reference |

Decision:

```text
Do not switch current demo to assets recipe yet.
```

The current 12-step recipe is more aligned with today's transcript and timeline-assisted video demo.

## 6. Low-risk Integration

Generated assets recipe was copied only as a sidecar:

```text
demo_backend/recipe_steps/demo_recipe_steps_assets.json
```

This does not affect the current default demo, because 8790 still loads:

```text
demo_backend/recipe_steps/demo_recipe_steps.json
```

## 7. Whether Current demo_backend Was Modified

Yes, but only by adding a sidecar file:

```text
demo_backend/recipe_steps/demo_recipe_steps_assets.json
```

No default backend logic was changed in this integration turn.

## 8. Impact on Working Video Demo

No expected impact.

The working demo remains on the current 12-step recipe and existing 8790/8791 logic. Baseline release zip exists before this sidecar integration.

## 9. Historical Assets Integrated

Integrated:

```text
adapter output as demo_recipe_steps_assets.json
```

Not integrated into runtime default:

```text
assets recipe as active recipe source
web-console-v0
backlog_features.py
tts_voice.py
video_demo_flow.py
summary samples
events samples
```

## 10. Assets For Reference

Useful references for later:

```text
third_party/ai-cooking-glasses-reusable-assets/docs/
third_party/ai-cooking-glasses-reusable-assets/examples/demo_runs/
third_party/ai-cooking-glasses-reusable-assets/examples/recipe_assets/
third_party/ai-cooking-glasses-reusable-assets/src_reference/web_console_v0/
third_party/ai-cooking-glasses-reusable-assets/src_reference/recipe_pipeline/
```

## 11. Do Not Integrate Yet

Deferred:

```text
full video transcription
Whisper / ffmpeg
Bilibili / Xiaohongshu / Douyin downloaders
additional Qwen real API chains
APP / BLE / SPP
Raspberry Pi
agentd rewrite
HUD font cross-compile
```

## 12. HUD Question Marks

HUD `??` remains intentionally out of scope for this turn.

Reason:

```text
Current backend already routes HUD through safe labels.
If ?? remains, likely zh_font.h lacks glyphs or agentd rendering needs rebuild.
Fixing that requires agentd/font work and cross-compilation, which was explicitly deferred.
```

## 13. Self-check

Passed:

```text
baseline release directory exists
baseline zip exists
asset repo cloned
adapter ran successfully
asset output exists
demo_recipe_steps_assets.json created
GET /api/auto/state still works through 8791 before runtime switching
```

No offline check was reported as real-device success.

## 14. Tomorrow Recommendation

1. First confirm the baseline zip can restore the working demo.
2. Then isolate and fix HUD `??`.
3. Then compare current 12-step recipe against `demo_recipe_steps_assets.json`.
4. If assets text is useful, merge selected HUD/TTS wording manually into the current 12-step file instead of replacing it wholesale.
5. Only after that consider adding a `recipe_source_mode=current/assets` switch.

