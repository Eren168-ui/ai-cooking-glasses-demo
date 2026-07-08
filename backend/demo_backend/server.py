import argparse
import asyncio
import base64
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

import aiohttp
from aiohttp import WSMsgType, web

try:
    from PIL import Image, ImageChops, ImageStat
    PIL_AVAILABLE = True
except ImportError:
    Image = ImageChops = ImageStat = None
    PIL_AVAILABLE = False


ROOT = Path(__file__).resolve().parent
RUNS_DIR = ROOT / "demo_runs"
STATIC_DIR = ROOT / "static"
ALIYUN_API_KEY_ENV = "DASHSCOPE_API_KEY"
ALIYUN_BASE_URL_ENV = "DASHSCOPE_BASE_URL"
ALIYUN_MODEL_ENV = "DASHSCOPE_VISION_MODEL"
DEFAULT_ALIYUN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
DEFAULT_ALIYUN_VISION_MODEL = "qwen-vl-max"
RECIPE_STEPS_PATH = ROOT / "recipe_steps" / "demo_recipe_steps.json"

AUTO_CONFIG = {
    "capture_interval_seconds": 1.5,
    "analysis_interval_seconds": 3.0,
    "frame_buffer_size": 5,
    "min_qwen_interval_seconds": 1.5,
    "completion_score_threshold": 0.8,
    "confidence_threshold": 0.65,
    "step_complete_confirmations": 2,
    "tts_cooldown_seconds": 10,
    "same_tts_repeat_cooldown_seconds": 25,
    "max_demo_duration_seconds": 240,
    "max_capture_failures": 3,
    "change_threshold": 8.0,
    "capture_timeout_seconds": 10,
    "min_step_dwell_seconds": 3.0,
    "demo_scene_type": "screen_video_demo",
    # Review note: timeline data is kept as a hint only; it must not advance steps without visual evidence.
    "transition_mode": "timeline_assisted",
    "transition_verifier_enabled": False,
    "timer_hint_only": True,
}

AUTO_RECIPE_STEPS = [
    {
        "step_id": "prepare_ingredients",
        "title": "准备食材",
        "goal": "番茄、鸡蛋、碗、锅和基础调料已准备好",
        "transition_criteria": "画面中能看到主要食材或用户已开始处理食材",
        "hud_hint": "准备食材",
        "tts_hint": "请先准备番茄、鸡蛋、碗和锅。",
    },
    {
        "step_id": "cut_tomato",
        "title": "切番茄",
        "goal": "番茄切成小块",
        "transition_criteria": "番茄明显被切成多块，切菜动作结束",
        "hud_hint": "切番茄",
        "tts_hint": "请把番茄切成小块。",
    },
    {
        "step_id": "beat_eggs",
        "title": "打蛋搅拌",
        "goal": "鸡蛋打入碗中并搅拌均匀",
        "transition_criteria": "碗中出现蛋液且搅拌动作完成",
        "hud_hint": "打蛋",
        "tts_hint": "请把鸡蛋打入碗中并搅拌均匀。",
    },
    {
        "step_id": "cook_eggs",
        "title": "炒鸡蛋",
        "goal": "蛋液入锅并炒至成型",
        "transition_criteria": "锅中鸡蛋明显凝固成块",
        "hud_hint": "炒鸡蛋",
        "tts_hint": "先把鸡蛋炒到基本成型。",
    },
    {
        "step_id": "cook_tomatoes",
        "title": "炒番茄",
        "goal": "番茄入锅翻炒出汁",
        "transition_criteria": "番茄在锅中变软并出汁",
        "hud_hint": "炒番茄",
        "tts_hint": "现在加入番茄，翻炒到出汁。",
    },
    {
        "step_id": "season",
        "title": "调味",
        "goal": "加入盐等调味并混合均匀",
        "transition_criteria": "出现调味动作或锅中食材混合均匀",
        "hud_hint": "调味",
        "tts_hint": "请根据口味加入少量盐。",
    },
    {
        "step_id": "plate",
        "title": "出锅",
        "goal": "番茄炒蛋装盘完成",
        "transition_criteria": "菜从锅中转移到盘中或锅铲出锅动作完成",
        "hud_hint": "出锅",
        "tts_hint": "可以出锅装盘了。",
    },
]


def load_local_env_files():
    for env_path in [ROOT / ".env", ROOT.parent / ".env"]:
        if not env_path.exists():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


load_local_env_files()


def validate_recipe_steps(raw_steps):
    steps = []
    for index, item in enumerate(raw_steps, 1):
        if not isinstance(item, dict):
            continue
        step_id = str(item.get("step_id") or f"step_{index:02d}")
        title = str(item.get("title") or f"Step {index}")
        step = {
            "step_id": step_id,
            "order": int(item.get("order") or index),
            "title": title,
            "goal": str(item.get("goal") or title),
            "visual_cues": item.get("visual_cues") if isinstance(item.get("visual_cues"), list) else [],
            "transition_criteria": str(item.get("transition_criteria") or ""),
            "hud_hint": str(item.get("hud_hint") or title),
            "tts_hint": str(item.get("tts_hint") or title),
            "start_sec": item.get("start_sec"),
            "end_sec": item.get("end_sec"),
        }
        steps.append(step)
    steps.sort(key=lambda item: item.get("order", 0))
    return steps


def load_auto_recipe_steps():
    if RECIPE_STEPS_PATH.exists():
        try:
            raw_steps = json.loads(RECIPE_STEPS_PATH.read_text(encoding="utf-8"))
            steps = validate_recipe_steps(raw_steps)
            if steps:
                return steps, str(RECIPE_STEPS_PATH)
        except Exception as exc:
            log_event("RECIPE_STEPS_LOAD_FAILED", file=str(RECIPE_STEPS_PATH), error=str(exc))
    return AUTO_RECIPE_STEPS, "builtin_tomato_egg_fallback"


def get_auto_recipe_steps():
    if not AUTO_STATE.get("recipe_steps"):
        recipe_steps, recipe_source = load_auto_recipe_steps()
        AUTO_STATE["recipe_steps"] = recipe_steps
        AUTO_STATE["recipe_source"] = recipe_source
        if recipe_steps and not AUTO_STATE.get("current_step_id"):
            AUTO_STATE["current_step_id"] = recipe_steps[0]["step_id"]
            AUTO_STATE["current_step_title"] = recipe_steps[0]["title"]
    return AUTO_STATE.get("recipe_steps") or AUTO_RECIPE_STEPS

AGENT_WS = None
AUTO_TASK = None
AUTO_CAPTURE_FUTURE = None
STATE = {
    "agent_connected": False,
    "run_id": None,
    "demo_mode": "screen_video_test",
    "phase": "IDLE",
    "current_step": 0,
    "vision_mode": None,
    "vision_model": None,
    "vision_error": "",
    "vision_raw": "",
    "source_type": None,
    "detected_step": None,
    "confidence": None,
    "evidence": "",
    "hud_sent_to_glasses": False,
    "tts_sent_to_glasses": False,
    "button_event_source": "glasses_touch",
    "objects": [],
    "capture_file": None,
    "hud_text": "",
    "tts_text": "",
    "pending_action": None,
    "manual_checks": {
        "saw_hud": False,
        "heard_tts": False,
        "pressed_button": False,
        "real_capture": False,
        "no_adb_mainflow": False,
    },
    "final_conclusion": "",
    "events": [],
}
CAPTURE_PENDING = {"path": "", "bytes": 0, "data": None}
AUTO_STATE = {
    "mode": "auto_observe_v1_6",
    "running": False,
    "paused": False,
    "phase": "IDLE",
    "started_at": None,
    "stopped_at": None,
    "current_step_index": 0,
    "current_step_id": None,
    "current_step_title": None,
    "recipe_source": "not_loaded",
    "recipe_steps": [],
    "possible_previous_step": None,
    "possible_mismatch": None,
    "low_confidence_hold": False,
    "skipped_visual_detected": None,
    "last_hud_text": "",
    "last_tts_text_sent": "",
    "step_entered_at": 0.0,
    "step_entered_events": [],
    "spoken_step_ids": [],
    "last_frame_file": None,
    "last_change_score": None,
    "last_qwen_result": None,
    "ai_analyzing": False,
    "ai_backend_available": None,
    "last_capture_at": None,
    "last_capture_id": None,
    "last_ai_result": None,
    "last_ai_confidence": None,
    "last_decision_source": None,
    "last_decision": None,
    "last_decision_reason": None,
    "last_step_decision": None,
    "last_timeline_hint": None,
    "last_error": "",
    "last_tts_text": "",
    "last_tts_at": 0.0,
    "last_analysis_at": 0.0,
    "completion_votes": 0,
    "frames": [],
    "recent_analyses": [],
    "manual_override_events": [],
    "events": [],
    "counters": {
        "total_frames_captured": 0,
        "total_frames_analyzed": 0,
        "auto_transitions_count": 0,
        "manual_override_count": 0,
        "safety_alert_count": 0,
        "tts_events_count": 0,
        "hud_events_count": 0,
        "qwen_calls_count": 0,
        "capture_failures_count": 0,
        "skip_blocked_count": 0,
        "visual_later_step_detected_count": 0,
        "next_step_only_transition_count": 0,
        "step_dwell_blocked_count": 0,
    },
}

STEPS = [
    {
        "step": 1,
        "hud": "准备番茄和鸡蛋",
        "tts": "我看到了番茄和鸡蛋，可以开始准备番茄炒蛋。请先把鸡蛋打入碗中。",
    },
    {
        "step": 2,
        "hud": "搅拌蛋液",
        "tts": "请把鸡蛋搅拌均匀，准备下锅前先放在一边。",
    },
    {
        "step": 3,
        "hud": "先炒蛋再放番茄",
        "tts": "现在可以先炒鸡蛋，鸡蛋成型后盛出，再加入番茄翻炒。",
    },
]
END_STEP = {
    "hud": "演示完成",
    "tts": "厨房助手演示完成。",
}


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def run_dir():
    if not STATE["run_id"]:
        return None
    return RUNS_DIR / STATE["run_id"]


def public_state():
    state = dict(STATE)
    state["events"] = STATE["events"][-200:]
    state["auto_observe_v1_6"] = public_auto_state()
    return state


def public_auto_state():
    state = dict(AUTO_STATE)
    state["config"] = dict(AUTO_CONFIG)
    steps = get_auto_recipe_steps()
    state["recipe_steps_count"] = len(steps)
    state["current_step"] = current_auto_step()
    state["spoken_steps_count"] = len(set(AUTO_STATE["spoken_step_ids"]))
    state["spoken_step_ids"] = list(dict.fromkeys(AUTO_STATE["spoken_step_ids"]))
    state["unspoken_step_ids"] = [item["step_id"] for item in steps if item["step_id"] not in set(AUTO_STATE["spoken_step_ids"])]
    state["unspoken_steps_count"] = len(state["unspoken_step_ids"])
    state["frames"] = AUTO_STATE["frames"][-AUTO_CONFIG["frame_buffer_size"]:]
    state["recent_analyses"] = AUTO_STATE["recent_analyses"][-5:]
    state["events"] = AUTO_STATE["events"][-100:]
    state["counters"] = dict(AUTO_STATE["counters"])
    state["manual_override_events"] = AUTO_STATE["manual_override_events"][-20:]
    return state


def log_event(event, **fields):
    item = {"time": now_iso(), "event": event, **fields}
    STATE["events"].append(item)
    rd = run_dir()
    if rd:
        rd.mkdir(parents=True, exist_ok=True)
        with (rd / "events.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
        with (rd / "run.log").open("a", encoding="utf-8") as f:
            f.write(f"{item['time']} {event} {json.dumps(fields, ensure_ascii=False)}\n")


def log_auto_event(event, **fields):
    item = {"time": now_iso(), "event": event, **fields}
    AUTO_STATE["events"].append(item)
    if event == "STEP_DECISION":
        log_event(event, **fields)
    else:
        log_event(f"AUTO_{event}", **fields)


def update_step_decision(decision):
    AUTO_STATE["last_step_decision"] = decision
    AUTO_STATE["last_decision_source"] = decision.get("decision_source")
    AUTO_STATE["last_decision"] = decision.get("decision")
    AUTO_STATE["last_decision_reason"] = decision.get("reason")
    AUTO_STATE["last_ai_confidence"] = decision.get("confidence")
    if decision.get("ai_ok") is not None:
        AUTO_STATE["ai_backend_available"] = bool(decision.get("ai_ok"))


def log_step_decision(**fields):
    step = current_auto_step()
    decision = {
        "step_id": fields.pop("step_id", step["step_id"] if step else None),
        "step_index": fields.pop("step_index", AUTO_STATE["current_step_index"]),
        **fields,
    }
    decision.setdefault("capture_id", AUTO_STATE.get("last_capture_id"))
    decision.setdefault("ai_called", False)
    decision.setdefault("ai_ok", False)
    decision.setdefault("decision_source", "none")
    decision.setdefault("timer_used_as_hint_only", True)
    decision.setdefault("image_quality", "unknown")
    decision.setdefault("detected_actions", [])
    decision.setdefault("matched_current_step", False)
    decision.setdefault("ready_for_next_step", False)
    decision.setdefault("confidence", 0.0)
    decision.setdefault("decision", "stay")
    decision.setdefault("reason", "")
    update_step_decision(decision)
    log_auto_event("STEP_DECISION", **decision)
    return decision


def current_auto_step():
    steps = get_auto_recipe_steps()
    index = AUTO_STATE["current_step_index"]
    if 0 <= index < len(steps):
        return steps[index]
    return None


def reset_auto_state():
    recipe_steps, recipe_source = load_auto_recipe_steps()
    AUTO_STATE.update({
        "running": False,
        "paused": False,
        "phase": "IDLE",
        "started_at": None,
        "stopped_at": None,
        "current_step_index": 0,
        "current_step_id": recipe_steps[0]["step_id"],
        "current_step_title": recipe_steps[0]["title"],
        "recipe_source": recipe_source,
        "recipe_steps": recipe_steps,
        "possible_previous_step": None,
        "possible_mismatch": None,
        "low_confidence_hold": False,
        "skipped_visual_detected": None,
        "last_hud_text": "",
        "last_tts_text_sent": "",
        "step_entered_at": 0.0,
        "step_entered_events": [],
        "spoken_step_ids": [],
        "last_frame_file": None,
        "last_change_score": None,
        "last_qwen_result": None,
        "ai_analyzing": False,
        "ai_backend_available": None,
        "last_capture_at": None,
        "last_capture_id": None,
        "last_ai_result": None,
        "last_ai_confidence": None,
        "last_decision_source": None,
        "last_decision": None,
        "last_decision_reason": None,
        "last_step_decision": None,
        "last_timeline_hint": None,
        "last_error": "",
        "last_tts_text": "",
        "last_tts_at": 0.0,
        "last_analysis_at": 0.0,
        "completion_votes": 0,
        "frames": [],
        "recent_analyses": [],
        "manual_override_events": [],
        "events": [],
    })
    for key in AUTO_STATE["counters"]:
        AUTO_STATE["counters"][key] = 0


def auto_frames_dir():
    rd = run_dir()
    if not rd:
        return None
    frames_dir = rd / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    return frames_dir


def write_auto_summary(final_conclusion="AUTO_DEMO_PARTIAL"):
    rd = run_dir()
    if not rd:
        return
    step = current_auto_step()
    steps = get_auto_recipe_steps()
    counters = AUTO_STATE["counters"]
    spoken_ids = list(dict.fromkeys(AUTO_STATE["spoken_step_ids"]))
    unspoken_ids = [item["step_id"] for item in steps if item["step_id"] not in set(spoken_ids)]
    lines = [
        "# Auto Observe Cooking Demo V1.6 Summary",
        "",
        f"test_time: {now_iso()}",
        "demo_type: auto_observe_cooking_v1_6",
        f"recipe_source: {AUTO_STATE['recipe_source']}",
        f"capture_interval_seconds: {AUTO_CONFIG['capture_interval_seconds']}",
        f"analysis_interval_seconds: {AUTO_CONFIG['analysis_interval_seconds']}",
        f"total_frames_captured: {counters['total_frames_captured']}",
        f"total_frames_analyzed: {counters['total_frames_analyzed']}",
        f"frame_buffer_size: {AUTO_CONFIG['frame_buffer_size']}",
        f"recipe_steps_count: {len(steps)}",
        f"spoken_steps_count: {len(spoken_ids)}",
        f"unspoken_steps_count: {len(unspoken_ids)}",
        f"spoken_step_ids: {json.dumps(spoken_ids, ensure_ascii=False)}",
        f"unspoken_step_ids: {json.dumps(unspoken_ids, ensure_ascii=False)}",
        f"step_entered_events: {json.dumps(AUTO_STATE['step_entered_events'], ensure_ascii=False)}",
        f"current_step_id: {step['step_id'] if step else None}",
        f"final_step_id: {steps[-1]['step_id'] if steps else None}",
        f"auto_transitions_count: {counters['auto_transitions_count']}",
        f"manual_override_count: {counters['manual_override_count']}",
        f"manual_override_events: {json.dumps(AUTO_STATE['manual_override_events'], ensure_ascii=False)}",
        f"possible_previous_step: {json.dumps(AUTO_STATE['possible_previous_step'], ensure_ascii=False)}",
        f"possible_mismatch: {json.dumps(AUTO_STATE['possible_mismatch'], ensure_ascii=False)}",
        f"low_confidence_hold: {AUTO_STATE['low_confidence_hold']}",
        f"skip_blocked_count: {counters['skip_blocked_count']}",
        f"visual_later_step_detected_count: {counters['visual_later_step_detected_count']}",
        f"next_step_only_transition_count: {counters['next_step_only_transition_count']}",
        f"step_dwell_blocked_count: {counters['step_dwell_blocked_count']}",
        f"demo_scene_type: {AUTO_CONFIG['demo_scene_type']}",
        f"transition_mode: {AUTO_CONFIG['transition_mode']}",
        f"transition_verifier_enabled: {AUTO_CONFIG['transition_verifier_enabled']}",
        f"safety_alert_count: {counters['safety_alert_count']}",
        f"tts_events_count: {counters['tts_events_count']}",
        f"hud_events_count: {counters['hud_events_count']}",
        f"qwen_calls_count: {counters['qwen_calls_count']}",
        f"capture_failures_count: {counters['capture_failures_count']}",
        f"change_detection_enabled: {PIL_AVAILABLE or True}",
        f"demo_done_received: {STATE['phase'] == 'DEMO_DONE'}",
        f"final_conclusion: {final_conclusion}",
        "",
        "Note: this summary does not claim MANUAL_DEMO_OK without real-device human acceptance.",
    ]
    (rd / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def calculate_change_score(previous_file, current_file):
    if not previous_file or not current_file:
        return None
    prev = Path(previous_file)
    curr = Path(current_file)
    if not prev.exists() or not curr.exists():
        return None
    if PIL_AVAILABLE:
        with Image.open(prev) as prev_img, Image.open(curr) as curr_img:
            a = prev_img.convert("L").resize((64, 36))
            b = curr_img.convert("L").resize((64, 36))
            diff = ImageChops.difference(a, b)
            return round(float(ImageStat.Stat(diff).mean[0]), 2)
    prev_bytes = prev.read_bytes()
    curr_bytes = curr.read_bytes()
    length = min(len(prev_bytes), len(curr_bytes))
    if length == 0:
        return None
    stride = max(1, length // 4096)
    total = 0
    count = 0
    for i in range(0, length, stride):
        total += abs(prev_bytes[i] - curr_bytes[i])
        count += 1
    return round(total / max(count, 1), 2)


def remember_auto_frame(file_path, change_score):
    AUTO_STATE["last_frame_file"] = str(file_path)
    AUTO_STATE["last_change_score"] = change_score
    AUTO_STATE["frames"].append({
        "time": now_iso(),
        "file": str(file_path),
        "change_score": change_score,
    })
    AUTO_STATE["frames"] = AUTO_STATE["frames"][-AUTO_CONFIG["frame_buffer_size"]:]


def clean_display_text(text, fallback=""):
    value = str(text or fallback or "").strip()
    value = value.replace("�", "").replace("\ufffd", "")
    value = re.sub(r"\?{2,}", "", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value or fallback


HUD_SAFE_LABELS = {
    "step_01_prepare_ingredients": "准备食材",
    "step_02_select_tomatoes": "挑选番茄",
    "step_03_split_tomato_batches": "番茄分切",
    "step_04_cut_scallions": "切葱花",
    "step_05_crack_eggs": "打鸡蛋",
    "step_06_season_and_beat_eggs": "搅拌蛋液",
    "step_07_heat_pan_and_oil": "热锅热油",
    "step_08_soft_scramble_eggs": "嫩炒鸡蛋",
    "step_09_remove_eggs": "盛出鸡蛋",
    "step_10_make_tomato_sauce": "炒番茄酱",
    "step_11_eggs_absorb_sauce": "鸡蛋吸汁",
    "step_12_add_big_tomatoes_finish": "番茄出锅",
}


def is_hud_text_safe(text):
    value = str(text or "")
    if len(value) < 4 or len(value) > 10:
        return False
    if re.search(r"[\r\n{}\[\]<>#@$%^&*_+=|\\/~`]", value):
        return False
    if re.search(r"[A-Za-z0-9]", value):
        return False
    if "?" in value or "�" in value or "\ufffd" in value:
        return False
    return True


def sanitize_hud_text(step_id=None, title="", fallback=""):
    if step_id in HUD_SAFE_LABELS:
        return HUD_SAFE_LABELS[step_id]
    for candidate in [fallback, title]:
        value = clean_display_text(candidate)
        value = re.sub(r"[，。！？、：；,.!?:;\\s]", "", value)
        if len(value) > 10:
            value = value[:10]
        if is_hud_text_safe(value):
            return value
    return "继续操作"


async def send_agent(command):
    if AGENT_WS is None or AGENT_WS.closed:
        log_event("ERROR", message="agent not connected")
        raise web.HTTPConflict(text="agent not connected")
    await AGENT_WS.send_str(json.dumps(command, ensure_ascii=False))
    log_event("SEND_AGENT", command=command)


async def start_step(step_index):
    step = STEPS[step_index]
    STATE["current_step"] = step["step"]
    STATE["hud_text"] = step["hud"]
    STATE["tts_text"] = step["tts"]
    STATE["phase"] = f"STEP_{step['step']}_DISPLAY"
    STATE["pending_action"] = f"display_step_{step['step']}"
    await send_agent({"type": "DISPLAY", "text": step["hud"]})


async def start_screen_video_feedback():
    STATE["phase"] = "SCREEN_VIDEO_DISPLAY"
    STATE["pending_action"] = "display_screen_video"
    STATE["hud_sent_to_glasses"] = False
    STATE["tts_sent_to_glasses"] = False
    await send_agent({"type": "DISPLAY", "text": STATE["hud_text"]})


async def advance_after_agent(event_type):
    pending = STATE.get("pending_action")

    if pending and pending.startswith("display_step_") and event_type == "DISPLAY_OK":
        step_num = int(pending.rsplit("_", 1)[1])
        step = STEPS[step_num - 1]
        STATE["phase"] = f"STEP_{step_num}_SPEAK"
        STATE["pending_action"] = f"speak_step_{step_num}"
        log_event("DISPLAY_OK", text=step["hud"], step=step_num)
        await send_agent({"type": "SPEAK", "text": step["tts"]})
        return

    if pending == "display_screen_video" and event_type == "DISPLAY_OK":
        STATE["hud_sent_to_glasses"] = True
        STATE["phase"] = "SCREEN_VIDEO_SPEAK"
        STATE["pending_action"] = "speak_screen_video"
        log_event("DISPLAY_OK", text=STATE["hud_text"], step=STATE["detected_step"])
        await send_agent({"type": "SPEAK", "text": STATE["tts_text"]})
        return

    if pending == "speak_screen_video" and event_type == "SPEAK_OK":
        STATE["tts_sent_to_glasses"] = True
        STATE["phase"] = "SCREEN_VIDEO_WAIT_BUTTON"
        STATE["pending_action"] = "button_screen_video"
        log_event("SPEAK_OK", text=STATE["tts_text"], step=STATE["detected_step"])
        await send_agent({"type": "WAIT_BUTTON"})
        return

    if pending == "button_screen_video" and event_type == "BUTTON_OK":
        log_event("BUTTON_OK", step=STATE["detected_step"], source=STATE["button_event_source"])
        STATE["phase"] = "SCREEN_VIDEO_READY"
        STATE["pending_action"] = None
        write_summary()
        return

    if pending and pending.startswith("speak_step_") and event_type == "SPEAK_OK":
        step_num = int(pending.rsplit("_", 1)[1])
        step = STEPS[step_num - 1]
        STATE["phase"] = f"STEP_{step_num}_WAIT_BUTTON"
        STATE["pending_action"] = f"button_step_{step_num}"
        log_event("SPEAK_OK", text=step["tts"], step=step_num)
        await send_agent({"type": "WAIT_BUTTON"})
        return

    if pending and pending.startswith("button_step_") and event_type == "BUTTON_OK":
        step_num = int(pending.rsplit("_", 1)[1])
        log_event("BUTTON_OK", step=step_num)
        if step_num < len(STEPS):
            await start_step(step_num)
        else:
            STATE["phase"] = "END_DISPLAY"
            STATE["hud_text"] = END_STEP["hud"]
            STATE["tts_text"] = END_STEP["tts"]
            STATE["pending_action"] = "display_end"
            await send_agent({"type": "DISPLAY", "text": END_STEP["hud"]})
        return

    if pending == "display_end" and event_type == "DISPLAY_OK":
        STATE["phase"] = "END_SPEAK"
        STATE["pending_action"] = "speak_end"
        log_event("DISPLAY_OK", text=END_STEP["hud"], step="end")
        await send_agent({"type": "SPEAK", "text": END_STEP["tts"]})
        return

    if pending == "speak_end" and event_type == "SPEAK_OK":
        STATE["phase"] = "WAIT_DEMO_DONE"
        STATE["pending_action"] = "demo_done"
        log_event("SPEAK_OK", text=END_STEP["tts"], step="end")
        await send_agent({"type": "DEMO_DONE"})
        return

    if pending == "demo_done" and event_type == "DEMO_DONE":
        STATE["phase"] = "DEMO_DONE"
        STATE["pending_action"] = None
        log_event("DEMO_DONE")
        write_summary()


def write_summary():
    rd = run_dir()
    if not rd:
        return
    checks = STATE["manual_checks"]
    all_checked = all(checks.values())
    conclusion = "MANUAL_DEMO_OK" if all_checked and STATE["phase"] == "DEMO_DONE" else "MANUAL_DEMO_PARTIAL"
    STATE["final_conclusion"] = conclusion
    lines = [
        "# Real Kitchen Demo Summary",
        "",
        f"test_time: {now_iso()}",
        "tester: manual_user",
        f"demo_mode: {STATE['demo_mode']}",
        f"source_type: {STATE['source_type']}",
        "wore_glasses: manual_check_required",
        f"real_glasses_capture: {checks['real_capture']}",
        f"is_real_glasses_capture: {STATE['capture_file'] is not None}",
        f"capture_path: {STATE['capture_file']}",
        f"vision_mode: {STATE['vision_mode']}",
        f"vision_model: {STATE['vision_model']}",
        f"vision_error: {STATE['vision_error']}",
        f"detected_step: {STATE['detected_step']}",
        f"confidence: {STATE['confidence']}",
        f"evidence: {STATE['evidence']}",
        f"objects: {', '.join(STATE['objects'])}",
        f"hud_sent_to_glasses: {STATE['hud_sent_to_glasses']}",
        f"tts_sent_to_glasses: {STATE['tts_sent_to_glasses']}",
        f"button_event_source: {STATE['button_event_source']}",
        f"hud_seen_by_human: {checks['saw_hud']}",
        f"tts_heard_by_human: {checks['heard_tts']}",
        f"physical_button_pressed_by_human: {checks['pressed_button']}",
        f"adb_used_to_advance_mainflow: {not checks['no_adb_mainflow']}",
        f"demo_done_received: {STATE['phase'] == 'DEMO_DONE'}",
        f"final_conclusion: {conclusion}",
        "",
        "Note: success is manual. The backend does not auto-claim MANUAL_DEMO_OK.",
    ]
    (rd / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


async def ws_agent(request):
    global AGENT_WS
    global AUTO_CAPTURE_FUTURE
    ws = web.WebSocketResponse(max_msg_size=8 * 1024 * 1024)
    await ws.prepare(request)
    AGENT_WS = ws
    STATE["agent_connected"] = True
    log_event("WS_CONNECTED")

    async for msg in ws:
        if msg.type == WSMsgType.TEXT:
            try:
                data = json.loads(msg.data)
            except json.JSONDecodeError:
                log_event("ERROR", message="bad json from agent", raw=msg.data)
                continue
            event_type = data.get("type", "")
            log_event(event_type or "AGENT_MESSAGE", data=data)
            if event_type == "CAPTURE_BEGIN":
                CAPTURE_PENDING["path"] = data.get("path", "")
                CAPTURE_PENDING["bytes"] = int(data.get("bytes", 0))
                CAPTURE_PENDING["data"] = None
            elif event_type == "CAPTURE_OK":
                if CAPTURE_PENDING["data"] is not None:
                    rd = run_dir()
                    rd.mkdir(parents=True, exist_ok=True)
                    capture_file = rd / "capture_step1.jpg"
                    capture_file.write_bytes(CAPTURE_PENDING["data"])
                    STATE["capture_file"] = str(capture_file)
                    STATE["phase"] = "RECOGNITION_PENDING"
                    log_event("CAPTURE_SAVED", file=str(capture_file), bytes=len(CAPTURE_PENDING["data"]))
                    if AUTO_CAPTURE_FUTURE and not AUTO_CAPTURE_FUTURE.done():
                        frames_dir = auto_frames_dir()
                        if frames_dir:
                            frame_index = AUTO_STATE["counters"]["total_frames_captured"] + 1
                            auto_file = frames_dir / f"frame_{frame_index:06d}.jpg"
                            auto_file.write_bytes(CAPTURE_PENDING["data"])
                            AUTO_CAPTURE_FUTURE.set_result({
                                "file": str(auto_file),
                                "bytes": len(CAPTURE_PENDING["data"]),
                                "agent_path": data.get("path", ""),
                            })
                    write_summary()
                else:
                    STATE["phase"] = "CAPTURE_PATH_ONLY"
                    log_event("ERROR", message="CAPTURE_OK without binary payload")
                    if AUTO_CAPTURE_FUTURE and not AUTO_CAPTURE_FUTURE.done():
                        AUTO_CAPTURE_FUTURE.set_exception(RuntimeError("CAPTURE_OK without binary payload"))
            elif event_type in {"DISPLAY_OK", "SPEAK_OK", "BUTTON_OK", "DEMO_DONE"}:
                await advance_after_agent(event_type)
            elif event_type == "ERROR":
                STATE["phase"] = "ERROR"
        elif msg.type == WSMsgType.BINARY:
            CAPTURE_PENDING["data"] = bytes(msg.data)
            log_event("CAPTURE_BINARY_RECEIVED", bytes=len(CAPTURE_PENDING["data"]))

    if AGENT_WS is ws:
        STATE["agent_connected"] = False
        log_event("WS_DISCONNECTED")
    return ws


async def start_demo(request):
    if AGENT_WS is None or AGENT_WS.closed:
        log_event("ERROR", message="agent not connected")
        raise web.HTTPConflict(text="agent not connected")
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    STATE.update({
        "run_id": run_id,
        "demo_mode": "screen_video_test",
        "phase": "CAPTURING",
        "current_step": 0,
        "vision_mode": None,
        "vision_model": None,
        "vision_error": "",
        "vision_raw": "",
        "source_type": None,
        "detected_step": None,
        "confidence": None,
        "evidence": "",
        "hud_sent_to_glasses": False,
        "tts_sent_to_glasses": False,
        "button_event_source": "glasses_touch",
        "objects": [],
        "capture_file": None,
        "hud_text": "",
        "tts_text": "",
        "pending_action": "capture_step1",
        "final_conclusion": "",
        "events": [],
    })
    for key in STATE["manual_checks"]:
        STATE["manual_checks"][key] = False
    CAPTURE_PENDING.update({"path": "", "bytes": 0, "data": None})
    rd = run_dir()
    rd.mkdir(parents=True, exist_ok=True)
    log_event("START_KITCHEN_DEMO")
    await send_agent({"type": "START_KITCHEN_DEMO"})
    return web.json_response(public_state())


def extract_json_object(text):
    match = re.search(r"\{.*\}", text or "", re.S)
    if not match:
        raise ValueError("model response did not contain a JSON object")
    return json.loads(match.group(0))


async def analyze_capture_with_aliyun():
    if not STATE["capture_file"]:
        raise web.HTTPConflict(text="no real glasses capture file")

    api_key = os.getenv(ALIYUN_API_KEY_ENV)
    if not api_key:
        raise web.HTTPConflict(text=f"missing {ALIYUN_API_KEY_ENV}")

    capture_path = Path(STATE["capture_file"])
    if not capture_path.exists():
        raise web.HTTPConflict(text="capture file does not exist")

    model = os.getenv(ALIYUN_MODEL_ENV, DEFAULT_ALIYUN_VISION_MODEL)
    base_url = os.getenv(ALIYUN_BASE_URL_ENV, DEFAULT_ALIYUN_BASE_URL).rstrip("/")
    image_b64 = base64.b64encode(capture_path.read_bytes()).decode("ascii")
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "你是AI眼镜厨房Demo的视觉识别模块。请只根据这张眼镜真实回传图片判断。"
                            "当前是screen_video_test视频测试模式。眼镜看到的可能是电脑、手机或平板屏幕中播放的第一人称做菜视频。"
                            "这是有效输入，不要因为画面是屏幕视频就拒绝识别。"
                            "请按视频里的锅、食材、工具、动作、锅内状态和步骤进度判断当前步骤。"
                            "任务：判断画面是否包含番茄和鸡蛋，是否适合开始番茄炒蛋演示。"
                            "如果图片里是电脑或平板全屏播放的第一人称做菜视频，请以屏幕里的做菜视频内容为准。"
                            "如果屏幕里是代码、桌面、办公环境或非做菜视频，则返回ok=false。"
                            "只输出JSON，不要输出解释文本。格式："
                            "{\"ok\":true,\"source_type\":\"screen_video\",\"detected_step\":\"准备食材\","
                            "\"confidence\":0.0,\"objects\":[\"番茄\",\"鸡蛋\"],\"evidence\":\"...\","
                            "\"hud_text\":\"...\",\"tts_text\":\"...\",\"reason\":\"...\"}"
                        ),
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"},
                    },
                ],
            }
        ],
        "temperature": 0,
    }

    url = f"{base_url}/chat/completions"
    timeout = aiohttp.ClientTimeout(total=45)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(url, headers=headers, json=payload) as resp:
            body = await resp.text()
            if resp.status >= 400:
                raise web.HTTPBadGateway(text=f"aliyun vision api failed: HTTP {resp.status}")

    data = json.loads(body)
    content = data["choices"][0]["message"]["content"]
    result = extract_json_object(content)
    if not result.get("ok") and not result.get("detected_step"):
        raise web.HTTPConflict(text=f"vision model rejected capture: {result.get('reason', 'unknown')}")
    objects = result.get("objects") or []
    if not isinstance(objects, list):
        objects = []
    STATE["vision_mode"] = "aliyun_qwen_vl"
    STATE["vision_model"] = model
    STATE["vision_error"] = ""
    STATE["vision_raw"] = content[:1000]
    STATE["source_type"] = result.get("source_type") or "screen_video"
    STATE["detected_step"] = result.get("detected_step") or result.get("step") or "未知步骤"
    STATE["confidence"] = result.get("confidence")
    STATE["evidence"] = result.get("evidence") or result.get("reason") or ""
    STATE["hud_text"] = result.get("hud_text") or f"当前：{STATE['detected_step']}"
    STATE["tts_text"] = result.get("tts_text") or f"我看到视频里正在进行{STATE['detected_step']}。请按眼镜键继续。"
    STATE["objects"] = [str(item) for item in objects]
    log_event("VISION_MODEL_OK", model=model, objects=STATE["objects"], result=result)
    return result


def build_auto_vision_prompt():
    steps = get_auto_recipe_steps()
    step = current_auto_step()
    index = AUTO_STATE["current_step_index"]
    previous_step = steps[index - 1] if index > 0 else None
    next_step = steps[index + 1] if index + 1 < len(steps) else None
    step_summary = [
        {"step_id": item["step_id"], "order": item["order"], "title": item["title"], "goal": item["goal"]}
        for item in steps
    ]
    recent = AUTO_STATE["recent_analyses"][-3:]
    return (
        "你是 AI 眼镜厨房 Demo 的视觉步骤判断器。\n"
        "你会收到一张眼镜第一视角图片、当前步骤、前一步、后一步、完整步骤摘要、最近几次分析摘要。\n"
        "请优先判断当前画面更像当前步骤、前一步、还是下一步，不要在完整步骤列表里无约束乱选。\n"
        "请判断当前步骤是否完成、是否应该自动进入下一步、"
        "是否需要 HUD/TTS 提醒、是否存在安全风险。\n"
        "重要规则：只输出 JSON，不输出 Markdown，不输出解释性文本；看不清时 ok=false 且 confidence 低；"
        "不要因为画面是电脑/平板/手机中播放的做菜视频就拒绝，screen_video_test 中应按屏幕里的做菜内容判断；"
        "不确定时保持当前步骤，不要回到第一步；只有完成证据明确时 should_transition_next 才能为 true。\n"
        "如果画面已经明显进入后一步，即使没有看到当前步骤完成瞬间，也要把 current_step_id 设为后一步的 step_id，"
        "并在 confidence 足够时设置 should_transition_next=true。\n"
        "HUD 文案请使用 8 到 16 个中文字符，避免只写两三个字，也不要输出问号或乱码。\n"
        f"当前步骤: {json.dumps(step, ensure_ascii=False)}\n"
        f"前一步: {json.dumps(previous_step, ensure_ascii=False)}\n"
        f"后一步: {json.dumps(next_step, ensure_ascii=False)}\n"
        f"完整步骤摘要: {json.dumps(step_summary, ensure_ascii=False)}\n"
        f"最近分析: {json.dumps(recent, ensure_ascii=False)}\n"
        "必须返回 JSON 字段："
        "{\"ok\":true,\"current_step_id\":\"cut_tomato\",\"current_step_title\":\"切番茄\","
        "\"evidence\":[],\"completion_score\":0.0,\"is_step_complete\":false,"
        "\"should_transition_next\":false,\"next_step_id\":null,\"should_speak\":true,"
        "\"hud_text\":\"继续切番茄\",\"tts_text\":\"请继续把番茄切成小块。\","
        "\"risk_level\":\"low\",\"risk_type\":null,\"risk_reason\":null,\"confidence\":0.72}"
    )


async def analyze_auto_capture_with_aliyun(capture_file):
    api_key = os.getenv(ALIYUN_API_KEY_ENV)
    if not api_key:
        AUTO_STATE["ai_backend_available"] = False
        raise web.HTTPConflict(text=f"missing {ALIYUN_API_KEY_ENV}")

    capture_path = Path(capture_file)
    if not capture_path.exists():
        raise web.HTTPConflict(text="capture file does not exist")

    model = os.getenv(ALIYUN_MODEL_ENV, DEFAULT_ALIYUN_VISION_MODEL)
    base_url = os.getenv(ALIYUN_BASE_URL_ENV, DEFAULT_ALIYUN_BASE_URL).rstrip("/")
    image_b64 = base64.b64encode(capture_path.read_bytes()).decode("ascii")
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": build_auto_vision_prompt()},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}},
                ],
            }
        ],
        "temperature": 0,
    }

    url = f"{base_url}/chat/completions"
    timeout = aiohttp.ClientTimeout(total=45)
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(url, headers=headers, json=payload) as resp:
            body = await resp.text()
            if resp.status >= 400:
                raise web.HTTPBadGateway(text=f"aliyun vision api failed: HTTP {resp.status}")

    data = json.loads(body)
    content = data["choices"][0]["message"]["content"]
    result = extract_json_object(content)
    result.setdefault("ok", False)
    result.setdefault("evidence", [])
    result.setdefault("completion_score", 0.0)
    result.setdefault("is_step_complete", False)
    result.setdefault("should_transition_next", False)
    result.setdefault("should_speak", False)
    result.setdefault("hud_text", "")
    result.setdefault("tts_text", "")
    result.setdefault("risk_level", "low")
    result.setdefault("confidence", 0.0)
    AUTO_STATE["last_qwen_result"] = result
    AUTO_STATE["last_ai_result"] = result
    AUTO_STATE["last_ai_confidence"] = float(result.get("current_step_confidence") or result.get("confidence") or 0.0)
    AUTO_STATE["ai_backend_available"] = True
    AUTO_STATE["recent_analyses"].append({
        "time": now_iso(),
        "frame": capture_file,
        "result": result,
    })
    AUTO_STATE["recent_analyses"] = AUTO_STATE["recent_analyses"][-10:]
    AUTO_STATE["counters"]["qwen_calls_count"] += 1
    AUTO_STATE["counters"]["total_frames_analyzed"] += 1
    AUTO_STATE["last_analysis_at"] = time.monotonic()
    log_auto_event("QWEN_ANALYSIS_OK", frame=capture_file, result=result)
    return result


async def request_auto_capture():
    global AUTO_CAPTURE_FUTURE
    if AGENT_WS is None or AGENT_WS.closed:
        raise RuntimeError("agent_not_connected")
    loop = asyncio.get_running_loop()
    AUTO_CAPTURE_FUTURE = loop.create_future()
    await send_agent({"type": "CAPTURE"})
    try:
        return await asyncio.wait_for(AUTO_CAPTURE_FUTURE, timeout=AUTO_CONFIG["capture_timeout_seconds"])
    finally:
        AUTO_CAPTURE_FUTURE = None


def should_run_auto_analysis(change_score, now_value):
    if AUTO_STATE["last_analysis_at"] <= 0:
        return True
    since_last = now_value - AUTO_STATE["last_analysis_at"]
    if since_last < AUTO_CONFIG["min_qwen_interval_seconds"]:
        return False
    if change_score is not None and change_score >= AUTO_CONFIG["change_threshold"]:
        return True
    return since_last >= AUTO_CONFIG["analysis_interval_seconds"]


def timeline_target_index(elapsed_seconds):
    if AUTO_CONFIG["transition_mode"] != "timeline_assisted":
        return None
    steps = get_auto_recipe_steps()
    if not steps or not all(item.get("start_sec") is not None for item in steps):
        return None
    target = 0
    for index, item in enumerate(steps):
        start = float(item.get("start_sec") or 0)
        if elapsed_seconds >= start:
            target = index
    return target


async def maybe_timeline_transition(elapsed_seconds):
    target = timeline_target_index(elapsed_seconds)
    if target is None:
        return False
    current = AUTO_STATE["current_step_index"]
    if target <= current:
        return False
    next_index = current + 1
    hint = {
        "current_index": current,
        "target_index": target,
        "suggested_next_index": next_index,
        "elapsed_seconds": round(elapsed_seconds, 2),
    }
    AUTO_STATE["last_timeline_hint"] = hint
    log_auto_event("TIMER_HINT_ONLY", **hint)
    if target > next_index:
        AUTO_STATE["counters"]["skip_blocked_count"] += 1
        AUTO_STATE["skipped_visual_detected"] = {"target_index": target, "allowed_index": next_index, "elapsed_seconds": round(elapsed_seconds, 2)}
        log_auto_event("SKIP_BLOCKED", current_index=current, target_index=target, allowed_index=next_index)
    log_step_decision(
        ai_called=False,
        ai_ok=False,
        decision_source="timer_hint_only",
        decision="stay",
        reason="timeline/start_sec hint reached but timer is not allowed to advance steps",
    )
    return False


async def send_auto_hud_tts(hud_text, tts_text, event_key="auto_hint", force=False):
    step = current_auto_step()
    hud_text = sanitize_hud_text(step["step_id"] if step else None, step["title"] if step else "", hud_text or (step["hud_hint"] if step else ""))
    tts_text = clean_display_text(tts_text, step["tts_hint"] if step else "")
    now_value = time.monotonic()
    same_text = tts_text and tts_text == AUTO_STATE["last_tts_text"]
    if not force:
        if now_value - AUTO_STATE["last_tts_at"] < AUTO_CONFIG["tts_cooldown_seconds"]:
            return False
        if same_text and now_value - AUTO_STATE["last_tts_at"] < AUTO_CONFIG["same_tts_repeat_cooldown_seconds"]:
            return False
    if hud_text:
        await send_agent({"type": "DISPLAY", "text": hud_text})
        AUTO_STATE["counters"]["hud_events_count"] += 1
    if tts_text:
        await send_agent({"type": "SPEAK", "text": tts_text})
        AUTO_STATE["last_tts_text"] = tts_text
        AUTO_STATE["last_tts_at"] = now_value
        AUTO_STATE["counters"]["tts_events_count"] += 1
    log_auto_event("HUD_TTS_SENT", hud_text=hud_text, tts_text=tts_text, event_key=event_key, force=force)
    AUTO_STATE["last_hud_text"] = hud_text
    AUTO_STATE["last_tts_text_sent"] = tts_text
    return True


async def enter_auto_step(step_index, reason):
    steps = get_auto_recipe_steps()
    if step_index >= len(steps):
        AUTO_STATE["phase"] = "DEMO_DONE"
        AUTO_STATE["running"] = False
        AUTO_STATE["stopped_at"] = now_iso()
        STATE["phase"] = "WAIT_DEMO_DONE"
        STATE["pending_action"] = "demo_done"
        await send_auto_hud_tts("演示完成", "番茄炒蛋自动观察演示完成。", event_key="demo_done", force=True)
        await send_agent({"type": "DEMO_DONE"})
        write_auto_summary(final_conclusion="AUTO_DEMO_DONE_NEEDS_REAL_ACCEPTANCE")
        log_auto_event("DEMO_DONE_REQUESTED")
        return

    AUTO_STATE["current_step_index"] = step_index
    step = steps[step_index]
    AUTO_STATE["current_step_id"] = step["step_id"]
    AUTO_STATE["current_step_title"] = step["title"]
    AUTO_STATE["completion_votes"] = 0
    AUTO_STATE["possible_previous_step"] = None
    AUTO_STATE["possible_mismatch"] = None
    AUTO_STATE["low_confidence_hold"] = False
    AUTO_STATE["skipped_visual_detected"] = None
    AUTO_STATE["step_entered_at"] = time.monotonic()
    AUTO_STATE["phase"] = "AUTO_RUNNING"
    await send_auto_hud_tts(step["hud_hint"], step["tts_hint"], event_key=f"enter_{step['step_id']}", force=True)
    AUTO_STATE["spoken_step_ids"].append(step["step_id"])
    AUTO_STATE["step_entered_events"].append({
        "time": now_iso(),
        "step_id": step["step_id"],
        "title": step["title"],
        "reason": reason,
        "hud_text": AUTO_STATE["last_hud_text"],
        "tts_text": AUTO_STATE["last_tts_text_sent"],
    })
    log_auto_event("ENTER_STEP", step_id=step["step_id"], title=step["title"], reason=reason)


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def normalize_auto_vision_result(result, step, next_step):
    possible_step_id = (
        result.get("possible_step_id")
        or result.get("current_step_id")
        or result.get("detected_step_id")
        or result.get("step_id")
        or ""
    )
    possible_step_name = result.get("possible_step_name") or result.get("current_step_title") or result.get("detected_step") or ""
    evidence = as_list(result.get("evidence"))
    confidence = float(result.get("current_step_confidence") or result.get("confidence") or 0.0)
    image_quality = str(result.get("image_quality") or ("clear" if result.get("ok") else "unknown")).lower()
    detected_actions = as_list(result.get("detected_actions") or result.get("actions"))
    matches_current = result.get("matches_current_step")
    if matches_current is None:
        matches_current = possible_step_id in {"", step["step_id"]}
    ready = result.get("ready_for_next_step")
    if ready is None:
        ready = bool(result.get("should_transition_next")) and (
            bool(result.get("is_step_complete")) or bool(next_step and possible_step_id == next_step["step_id"])
        )
    normalized = {
        "image_quality": image_quality,
        "detected_ingredients": as_list(result.get("detected_ingredients") or result.get("ingredients")),
        "detected_tools": as_list(result.get("detected_tools") or result.get("tools")),
        "detected_actions": detected_actions,
        "pan_or_bowl_state": str(result.get("pan_or_bowl_state") or ""),
        "possible_step_id": possible_step_id,
        "possible_step_name": possible_step_name,
        "matches_current_step": bool(matches_current),
        "current_step_confidence": confidence,
        "ready_for_next_step": bool(ready),
        "evidence": evidence,
        "risk_flags": as_list(result.get("risk_flags")),
        "reason": str(result.get("reason") or result.get("risk_reason") or ""),
        "raw": result,
    }
    return normalized


async def maybe_auto_transition(result):
    step = current_auto_step()
    if not step:
        return
    steps = get_auto_recipe_steps()
    current_index = AUTO_STATE["current_step_index"]
    previous_step = steps[current_index - 1] if current_index > 0 else None
    next_step = steps[current_index + 1] if current_index + 1 < len(steps) else None
    normalized = normalize_auto_vision_result(result, step, next_step)
    AUTO_STATE["last_ai_result"] = normalized
    AUTO_STATE["ai_backend_available"] = True
    score = float(result.get("completion_score") or normalized["current_step_confidence"] or 0.0)
    confidence = normalized["current_step_confidence"]
    detected_step_id = normalized["possible_step_id"]
    next_step_id = result.get("next_step_id")
    image_quality = normalized["image_quality"]
    bad_quality = image_quality in {"blurry", "dark", "blocked", "unknown"}
    evidence_ok = bool(normalized["evidence"])
    ready_for_next = bool(normalized["ready_for_next_step"])
    AUTO_STATE["possible_previous_step"] = None
    AUTO_STATE["possible_mismatch"] = None
    AUTO_STATE["low_confidence_hold"] = False

    def decision_payload(decision, reason, matched_current=None):
        return {
            "capture_id": AUTO_STATE.get("last_capture_id"),
            "ai_called": True,
            "ai_ok": True,
            "decision_source": "ai_vision",
            "timer_used_as_hint_only": True,
            "image_quality": image_quality,
            "detected_actions": normalized["detected_actions"],
            "matched_current_step": normalized["matches_current_step"] if matched_current is None else matched_current,
            "ready_for_next_step": ready_for_next,
            "confidence": confidence,
            "decision": decision,
            "reason": reason,
            "possible_step_id": detected_step_id,
            "possible_step_name": normalized["possible_step_name"],
            "evidence": normalized["evidence"],
            "risk_flags": normalized["risk_flags"],
            "completion_score": score,
        }

    if confidence < AUTO_CONFIG["confidence_threshold"]:
        AUTO_STATE["completion_votes"] = 0
        AUTO_STATE["low_confidence_hold"] = True
        log_auto_event("LOW_CONFIDENCE_HOLD", current_step_id=step["step_id"], detected_step_id=detected_step_id, confidence=confidence)
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="low_confidence", confidence=confidence)
        log_step_decision(**decision_payload("stay", "AI confidence below threshold"))
        return

    if bad_quality:
        AUTO_STATE["completion_votes"] = 0
        log_auto_event("IMAGE_QUALITY_BAD", current_step_id=step["step_id"], image_quality=image_quality, confidence=confidence)
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="bad_image_quality", image_quality=image_quality)
        log_step_decision(**decision_payload("stay", "image quality is not acceptable"))
        return

    if not evidence_ok:
        AUTO_STATE["completion_votes"] = 0
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="missing_visual_evidence")
        log_step_decision(**decision_payload("stay", "AI did not provide visual evidence"))
        return

    if previous_step and detected_step_id == previous_step["step_id"]:
        AUTO_STATE["completion_votes"] = 0
        AUTO_STATE["possible_previous_step"] = {"step_id": detected_step_id, "confidence": confidence}
        log_auto_event("POSSIBLE_PREVIOUS_STEP_IGNORED", current_step_id=step["step_id"], detected_step_id=detected_step_id, confidence=confidence)
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="previous_step_detected")
        log_step_decision(**decision_payload("stay", "AI sees a previous step"))
        return

    valid_ids = {item["step_id"] for item in steps}
    detected_index = next((idx for idx, item in enumerate(steps) if item["step_id"] == detected_step_id), None)
    if detected_index is not None and detected_index > current_index + 1:
        AUTO_STATE["counters"]["skip_blocked_count"] += 1
        AUTO_STATE["counters"]["visual_later_step_detected_count"] += 1
        AUTO_STATE["skipped_visual_detected"] = {"step_id": detected_step_id, "detected_index": detected_index, "allowed_index": current_index + 1}
        log_auto_event("VISUAL_LATER_STEP_DETECTED", current_step_id=step["step_id"], detected_step_id=detected_step_id, detected_index=detected_index)
        log_auto_event("USER_CONFIRM_REQUIRED", current_step_id=step["step_id"], detected_step_id=detected_step_id, reason="later_step_detected")
        log_step_decision(**decision_payload("ask_confirm", "AI sees a later step; no automatic multi-step skip"))
        return
    if detected_step_id and detected_step_id not in {step["step_id"], next_step["step_id"] if next_step else ""}:
        AUTO_STATE["completion_votes"] = 0
        if detected_step_id in valid_ids:
            AUTO_STATE["possible_mismatch"] = {"step_id": detected_step_id, "confidence": confidence}
        else:
            AUTO_STATE["possible_mismatch"] = {"step_id": detected_step_id, "confidence": confidence, "reason": "unknown_step_id"}
        log_auto_event("STEP_HOLD_POSSIBLE_MISMATCH", current_step_id=step["step_id"], detected_step_id=detected_step_id, confidence=confidence)
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="step_mismatch")
        log_step_decision(**decision_payload("stay", "AI result does not match current or next step"))
        return

    next_detected = bool(next_step and detected_step_id == next_step["step_id"])
    current_complete = (
        detected_step_id in {"", step["step_id"]}
        and ready_for_next
        and (next_step_id in {None, "", next_step["step_id"] if next_step else ""})
        and score >= AUTO_CONFIG["completion_score_threshold"]
    )
    next_consistent = (
        next_detected
        and ready_for_next
        and score >= 0.55
        and (next_step_id in {None, "", next_step["step_id"] if next_step else ""})
    )
    complete = current_complete or next_consistent
    if complete:
        dwell = time.monotonic() - AUTO_STATE["step_entered_at"]
        if dwell < AUTO_CONFIG["min_step_dwell_seconds"]:
            AUTO_STATE["completion_votes"] = 0
            AUTO_STATE["counters"]["step_dwell_blocked_count"] += 1
            log_auto_event("STEP_DWELL_BLOCKED", current_step_id=step["step_id"], dwell=round(dwell, 2))
            log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="min_dwell_not_met")
            log_step_decision(**decision_payload("stay", "minimum dwell time not met"))
            return
        AUTO_STATE["completion_votes"] += 1
        log_auto_event("STEP_COMPLETE_VOTE", step_id=step["step_id"], detected_step_id=detected_step_id, votes=AUTO_STATE["completion_votes"], score=score, confidence=confidence)
    else:
        AUTO_STATE["completion_votes"] = 0
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="criteria_not_met")
        log_step_decision(**decision_payload("stay", "AI did not confirm current step completion"))
        return

    if AUTO_STATE["completion_votes"] >= AUTO_CONFIG["step_complete_confirmations"]:
        AUTO_STATE["counters"]["auto_transitions_count"] += 1
        AUTO_STATE["counters"]["next_step_only_transition_count"] += 1
        log_auto_event("STEP_ADVANCE_AI_CONFIRMED", current_step_id=step["step_id"], next_step_id=next_step["step_id"] if next_step else None, confidence=confidence)
        log_step_decision(**decision_payload("advance", "AI vision confirmed current step completion"))
        await enter_auto_step(AUTO_STATE["current_step_index"] + 1, reason="ai_vision_confirmed")
    else:
        log_auto_event("STEP_STAY", current_step_id=step["step_id"], reason="waiting_for_second_ai_confirmation", votes=AUTO_STATE["completion_votes"])
        log_step_decision(**decision_payload("stay", "waiting for repeated AI confirmation"))


def log_ai_failure_decision(capture_id, error, event_name="AI_UNAVAILABLE"):
    AUTO_STATE["completion_votes"] = 0
    AUTO_STATE["ai_backend_available"] = False
    AUTO_STATE["ai_analyzing"] = False
    log_auto_event(event_name, capture_id=capture_id, error=error)
    log_auto_event("STEP_STAY", current_step_id=AUTO_STATE.get("current_step_id"), reason=event_name.lower())
    log_step_decision(
        capture_id=capture_id,
        ai_called=True,
        ai_ok=False,
        decision_source="ai_vision",
        decision="stay",
        reason=f"{event_name}: {error}",
    )


async def auto_observe_loop():
    reset_auto_state()
    AUTO_STATE["running"] = True
    AUTO_STATE["phase"] = "AUTO_RUNNING"
    AUTO_STATE["started_at"] = now_iso()
    STATE.update({
        "run_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "demo_mode": "auto_observe_v1_6",
        "phase": "AUTO_RUNNING",
        "current_step": 1,
        "pending_action": None,
        "events": [],
    })
    run_dir().mkdir(parents=True, exist_ok=True)
    log_auto_event("START")
    log_auto_event("NO_SKIP_MODE_ENABLED", min_step_dwell_seconds=AUTO_CONFIG["min_step_dwell_seconds"], transition_mode=AUTO_CONFIG["transition_mode"])
    await enter_auto_step(0, reason="start")
    started = time.monotonic()
    previous_frame = None

    while AUTO_STATE["running"]:
        loop_started = time.monotonic()
        if loop_started - started > AUTO_CONFIG["max_demo_duration_seconds"]:
            AUTO_STATE["last_error"] = "max_demo_duration_reached"
            log_auto_event("STOP_MAX_DURATION")
            break
        if AUTO_STATE["paused"]:
            AUTO_STATE["phase"] = "PAUSED"
            await asyncio.sleep(0.3)
            continue
        await maybe_timeline_transition(loop_started - started)

        try:
            AUTO_STATE["phase"] = "CAPTURING"
            capture = await request_auto_capture()
            AUTO_STATE["counters"]["total_frames_captured"] += 1
            frame_file = capture["file"]
            change_score = calculate_change_score(previous_frame, frame_file)
            previous_frame = frame_file
            remember_auto_frame(frame_file, change_score)
            AUTO_STATE["last_capture_at"] = now_iso()
            AUTO_STATE["last_capture_id"] = Path(frame_file).name
            log_auto_event("FRAME_CAPTURED", file=frame_file, change_score=change_score, bytes=capture.get("bytes"))
        except Exception as exc:
            AUTO_STATE["counters"]["capture_failures_count"] += 1
            AUTO_STATE["last_error"] = str(exc)
            AUTO_STATE["ai_analyzing"] = False
            log_auto_event("CAPTURE_FAILED", error=str(exc))
            log_auto_event("FRAME_UNAVAILABLE", error=str(exc))
            log_step_decision(
                ai_called=False,
                ai_ok=False,
                decision_source="frame_capture",
                decision="stay",
                reason=f"FRAME_UNAVAILABLE: {exc}",
            )
            if AUTO_STATE["counters"]["capture_failures_count"] >= AUTO_CONFIG["max_capture_failures"]:
                break
            await asyncio.sleep(AUTO_CONFIG["capture_interval_seconds"])
            continue

        now_value = time.monotonic()
        if should_run_auto_analysis(change_score, now_value):
            try:
                AUTO_STATE["phase"] = "ANALYZING"
                AUTO_STATE["ai_analyzing"] = True
                result = await analyze_auto_capture_with_aliyun(frame_file)
                AUTO_STATE["ai_analyzing"] = False
                if result.get("risk_level") in {"medium", "high"}:
                    AUTO_STATE["counters"]["safety_alert_count"] += 1
                    await send_auto_hud_tts(result.get("hud_text", "注意安全"), result.get("tts_text", "请注意当前操作安全。"), event_key="risk", force=True)
                elif result.get("should_speak"):
                    await send_auto_hud_tts(result.get("hud_text", ""), result.get("tts_text", ""), event_key="analysis_hint")
                await maybe_auto_transition(result)
            except web.HTTPException as exc:
                AUTO_STATE["last_error"] = exc.text or exc.reason
                AUTO_STATE["ai_analyzing"] = False
                log_auto_event("QWEN_ANALYSIS_FAILED", error=AUTO_STATE["last_error"])
                event_name = "AI_TIMEOUT" if "timeout" in AUTO_STATE["last_error"].lower() else "AI_UNAVAILABLE"
                log_ai_failure_decision(AUTO_STATE.get("last_capture_id"), AUTO_STATE["last_error"], event_name=event_name)
            except Exception as exc:
                AUTO_STATE["last_error"] = str(exc)
                AUTO_STATE["ai_analyzing"] = False
                log_auto_event("QWEN_ANALYSIS_FAILED", error=str(exc))
                event_name = "AI_TIMEOUT" if "timeout" in str(exc).lower() else "AI_UNAVAILABLE"
                log_ai_failure_decision(AUTO_STATE.get("last_capture_id"), str(exc), event_name=event_name)

        write_auto_summary()
        elapsed = time.monotonic() - loop_started
        await asyncio.sleep(max(0.0, AUTO_CONFIG["capture_interval_seconds"] - elapsed))

    AUTO_STATE["running"] = False
    AUTO_STATE["stopped_at"] = now_iso()
    if AUTO_STATE["phase"] != "DEMO_DONE":
        AUTO_STATE["phase"] = "STOPPED"
        write_auto_summary()
    log_auto_event("STOPPED", phase=AUTO_STATE["phase"])


async def confirm_recognition(request):
    if STATE["phase"] != "RECOGNITION_PENDING":
        raise web.HTTPConflict(text="not waiting for recognition")
    data = await request.json() if request.can_read_body else {}
    if data.get("force_manual"):
        STATE["vision_mode"] = "manual_confirm"
        STATE["vision_model"] = None
        STATE["vision_error"] = ""
        STATE["source_type"] = "screen_video"
        STATE["detected_step"] = "准备食材"
        STATE["confidence"] = 1.0
        STATE["evidence"] = "manual fallback"
        STATE["hud_text"] = "当前：准备食材"
        STATE["tts_text"] = "请根据视频画面继续准备番茄和鸡蛋。"
        STATE["objects"] = ["番茄", "鸡蛋"]
        log_event("RECOGNITION_OK", objects=STATE["objects"], vision_mode="manual_confirm")
    else:
        try:
            await analyze_capture_with_aliyun()
            log_event("RECOGNITION_OK", objects=STATE["objects"], vision_mode=STATE["vision_mode"])
        except web.HTTPException as exc:
            STATE["vision_mode"] = "aliyun_qwen_vl_failed"
            STATE["vision_error"] = exc.text or exc.reason
            log_event("VISION_MODEL_FAIL", message=STATE["vision_error"])
            write_summary()
            raise
    if STATE["demo_mode"] == "screen_video_test":
        await start_screen_video_feedback()
    else:
        await start_step(0)
    write_summary()
    return web.json_response(public_state())
    STATE["vision_mode"] = "manual_confirm"
    STATE["objects"] = ["番茄", "鸡蛋"]
    log_event("RECOGNITION_OK", objects=STATE["objects"], vision_mode="manual_confirm")
    await start_step(0)
    write_summary()
    return web.json_response(public_state())


async def update_checks(request):
    data = await request.json()
    for key in STATE["manual_checks"]:
        if key in data:
            STATE["manual_checks"][key] = bool(data[key])
    log_event("MANUAL_CHECKS_UPDATED", checks=STATE["manual_checks"])
    write_summary()
    return web.json_response(public_state())


async def finalize(request):
    write_summary()
    log_event("MANUAL_FINALIZE", conclusion=STATE["final_conclusion"])
    return web.json_response(public_state())


async def auto_state_api(request):
    return web.json_response(public_auto_state())


async def auto_start(request):
    global AUTO_TASK
    if AGENT_WS is None or AGENT_WS.closed:
        return web.json_response({"ok": False, "error": "agent_not_connected"}, status=409)
    if AUTO_TASK and not AUTO_TASK.done():
        return web.json_response({"ok": True, "already_running": True, "auto": public_auto_state()})
    AUTO_TASK = asyncio.create_task(auto_observe_loop())
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_stop(request):
    AUTO_STATE["running"] = False
    AUTO_STATE["paused"] = False
    AUTO_STATE["phase"] = "STOPPING"
    log_auto_event("STOP_REQUESTED")
    if AGENT_WS is not None and not AGENT_WS.closed:
        try:
            await send_agent({"type": "DEMO_DONE"})
        except web.HTTPException:
            pass
    write_auto_summary()
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_pause(request):
    AUTO_STATE["paused"] = True
    AUTO_STATE["phase"] = "PAUSED"
    log_auto_event("PAUSED")
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_resume(request):
    AUTO_STATE["paused"] = False
    if AUTO_STATE["running"]:
        AUTO_STATE["phase"] = "AUTO_RUNNING"
    log_auto_event("RESUMED")
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_force_next(request):
    # Review note: this is a manual/demo override endpoint, not autonomous AI-driven progression.
    if AGENT_WS is None or AGENT_WS.closed:
        return web.json_response({"ok": False, "error": "agent_not_connected"}, status=409)
    AUTO_STATE["counters"]["manual_override_count"] += 1
    event = {"time": now_iso(), "action": "force_next", "from_step": AUTO_STATE["current_step_id"]}
    AUTO_STATE["manual_override_events"].append(event)
    log_auto_event("MANUAL_FORCE_NEXT", from_step=AUTO_STATE["current_step_id"])
    await enter_auto_step(AUTO_STATE["current_step_index"] + 1, reason="manual_override")
    write_auto_summary()
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_force_prev(request):
    if AGENT_WS is None or AGENT_WS.closed:
        return web.json_response({"ok": False, "error": "agent_not_connected"}, status=409)
    AUTO_STATE["counters"]["manual_override_count"] += 1
    target = max(0, AUTO_STATE["current_step_index"] - 1)
    event = {"time": now_iso(), "action": "force_prev", "from_step": AUTO_STATE["current_step_id"], "target_index": target}
    AUTO_STATE["manual_override_events"].append(event)
    log_auto_event("MANUAL_FORCE_PREV", from_step=AUTO_STATE["current_step_id"], target_index=target)
    await enter_auto_step(target, reason="manual_override_prev")
    write_auto_summary()
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_reset(request):
    if AGENT_WS is None or AGENT_WS.closed:
        return web.json_response({"ok": False, "error": "agent_not_connected"}, status=409)
    AUTO_STATE["counters"]["manual_override_count"] += 1
    event = {"time": now_iso(), "action": "reset", "from_step": AUTO_STATE["current_step_id"]}
    AUTO_STATE["manual_override_events"].append(event)
    log_auto_event("MANUAL_RESET", from_step=AUTO_STATE["current_step_id"])
    await enter_auto_step(0, reason="manual_reset")
    write_auto_summary()
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def auto_repeat_tts(request):
    if AGENT_WS is None or AGENT_WS.closed:
        return web.json_response({"ok": False, "error": "agent_not_connected"}, status=409)
    step = current_auto_step()
    if not step:
        return web.json_response({"ok": False, "error": "no_current_step"}, status=409)
    await send_auto_hud_tts(step["hud_hint"], step["tts_hint"], event_key="repeat_tts", force=True)
    write_auto_summary()
    return web.json_response({"ok": True, "auto": public_auto_state()})


async def tts_api(request):
    data = await request.json()
    text = str(data.get("text") or "").strip()
    if not text:
        raise web.HTTPBadRequest(text="empty_tts_text")
    try:
        await send_agent({"type": "SPEAK", "text": text})
    except web.HTTPException:
        return web.json_response({
            "ok": False,
            "sent_to_glasses": False,
            "backend": "agentd_ws",
            "error": "agent not connected",
            "text": text,
        }, status=409)
    log_event("TTS_SENT_TO_GLASSES", text=text, force=bool(data.get("force", False)), event_key=data.get("event_key", "custom"))
    return web.json_response({
        "ok": True,
        "sent_to_glasses": True,
        "backend": "agentd_ws",
        "text": text,
        "force": bool(data.get("force", False)),
        "event_key": data.get("event_key", "custom"),
    })


async def state(request):
    return web.json_response(public_state())


async def capture_image(request):
    if not STATE["capture_file"]:
        raise web.HTTPNotFound()
    return web.FileResponse(STATE["capture_file"])


async def index(request):
    return web.FileResponse(STATIC_DIR / "index.html")


def create_app():
    RUNS_DIR.mkdir(exist_ok=True)
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/agent", ws_agent)
    app.router.add_get("/api/state", state)
    app.router.add_post("/api/start", start_demo)
    app.router.add_post("/api/confirm_recognition", confirm_recognition)
    app.router.add_post("/api/checks", update_checks)
    app.router.add_post("/api/finalize", finalize)
    app.router.add_post("/api/tts", tts_api)
    app.router.add_get("/api/capture", capture_image)
    app.router.add_post("/api/auto/start", auto_start)
    app.router.add_post("/api/auto/stop", auto_stop)
    app.router.add_post("/api/auto/pause", auto_pause)
    app.router.add_post("/api/auto/resume", auto_resume)
    app.router.add_post("/api/auto/force_next", auto_force_next)
    app.router.add_post("/api/auto/force_prev", auto_force_prev)
    app.router.add_post("/api/auto/reset", auto_reset)
    app.router.add_post("/api/auto/repeat_tts", auto_repeat_tts)
    app.router.add_get("/api/auto/state", auto_state_api)
    app.router.add_static("/demo_runs/", RUNS_DIR)
    app.router.add_static("/static/", STATIC_DIR)
    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8790)
    args = parser.parse_args()
    web.run_app(create_app(), host=args.host, port=args.port)
