import argparse
import json
import mimetypes
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import requests
from flask import Flask, jsonify, request, send_file, send_from_directory
from flask import Response
from werkzeug.utils import secure_filename


APP_NAME = "aiglass-web-console-v0"
DEFAULT_CONSOLE_PORT = 8791
RESERVED_REAL_BACKEND_PORT = 8790
DEFAULT_TARGET = "http://127.0.0.1:8790"
VALID_MODES = {"offline", "replay", "hardware_video", "proxy"}
KITCHEN_STEPS = [
    {
        "id": "step_01_prepare_ingredients",
        "label": "准备食材",
        "prompt": "准备番茄、鸡蛋、盐、油、碗、案板、刀、锅和锅铲。",
        "amount": "番茄 2 个，鸡蛋 3 个，盐少量，油约 1 汤勺",
        "heat": "不开火",
        "timer": "",
        "warning": "先确认刀具放稳，食材和锅具都在操作区。",
        "what_glasses_checks": "画面里能看到番茄、鸡蛋、碗、锅或案板。",
    },
    {
        "id": "step_02_wash_tomato",
        "label": "清洗番茄",
        "prompt": "把番茄清洗干净，去掉表面污渍。",
        "amount": "番茄 2 个",
        "heat": "不开火",
        "timer": "",
        "warning": "水槽和案板切换时注意别把刀带进画面误判。",
        "what_glasses_checks": "看到完整番茄、水槽或清洗动作。",
    },
    {
        "id": "step_03_cut_tomato",
        "label": "切番茄",
        "prompt": "把番茄切成适合翻炒的小块。",
        "amount": "番茄 2 个",
        "heat": "不开火",
        "timer": "",
        "warning": "注意刀具，手指远离刀刃。",
        "what_glasses_checks": "完整番茄变成多个红色小块。",
    },
    {
        "id": "step_04_beat_eggs",
        "label": "打鸡蛋",
        "prompt": "把鸡蛋打入碗中，加一小撮盐，搅拌均匀。",
        "amount": "鸡蛋 3 个，盐一小撮",
        "heat": "不开火",
        "timer": "",
        "warning": "碗放到画面中心，避免看不清蛋液。",
        "what_glasses_checks": "碗中出现黄色蛋液，并有搅拌动作。",
    },
    {
        "id": "step_05_heat_pan_oil",
        "label": "热锅倒油",
        "prompt": "中火热锅，倒入约一汤勺油。",
        "amount": "食用油约 1 汤勺",
        "heat": "中火",
        "timer": "约 45 秒",
        "warning": "油温过高时先调小火，避免下蛋后焦化。",
        "what_glasses_checks": "锅在画面中心，锅底有油面反光。",
    },
    {
        "id": "step_06_fry_egg",
        "label": "炒鸡蛋",
        "prompt": "倒入蛋液，中火炒到刚凝固。",
        "amount": "刚才打好的蛋液",
        "heat": "中火",
        "timer": "约 30 秒",
        "warning": "鸡蛋刚凝固就准备盛出，避免炒老。",
        "what_glasses_checks": "锅中黄色蛋液从液态变成鸡蛋块。",
    },
    {
        "id": "step_07_remove_egg",
        "label": "盛出鸡蛋",
        "prompt": "把炒好的鸡蛋先盛到碗或盘中。",
        "amount": "炒好的鸡蛋",
        "heat": "关火或离火",
        "timer": "",
        "warning": "盛出时注意锅边烫手。",
        "what_glasses_checks": "锅中鸡蛋减少，碗或盘中出现鸡蛋块。",
    },
    {
        "id": "step_08_fry_tomato",
        "label": "下番茄翻炒",
        "prompt": "把番茄倒入锅中，中小火翻炒到出汁。",
        "amount": "切好的番茄 2 个",
        "heat": "中小火",
        "timer": "约 60-90 秒",
        "warning": "锅底发干或颜色变深时，先调小火。",
        "what_glasses_checks": "锅中出现红色番茄块、锅铲翻动和少量汤汁。",
    },
    {
        "id": "step_09_season",
        "label": "加盐调味",
        "prompt": "加入少量盐，可按口味加一点糖提鲜。",
        "amount": "盐少量，糖可选",
        "heat": "小火",
        "timer": "约 15 秒",
        "warning": "新手先少放，后面可以补。",
        "what_glasses_checks": "调料瓶、勺子或撒入动作靠近锅口。",
    },
    {
        "id": "step_10_add_egg_back",
        "label": "倒回鸡蛋",
        "prompt": "把刚才盛出的鸡蛋倒回锅里。",
        "amount": "番茄和鸡蛋",
        "heat": "中火",
        "timer": "约 30 秒",
        "warning": "倒回鸡蛋后不要长时间大火加热。",
        "what_glasses_checks": "锅中同时出现红色番茄和黄色鸡蛋。",
    },
    {
        "id": "step_11_reduce_sauce",
        "label": "翻炒收汁",
        "prompt": "翻炒 20 到 30 秒，让番茄汁包裹鸡蛋。",
        "amount": "番茄、鸡蛋、锅中汤汁",
        "heat": "中火",
        "timer": "20-30 秒",
        "warning": "汤汁明显变少就及时关火，避免糊锅。",
        "what_glasses_checks": "红黄食材混合，汤汁逐渐减少。",
    },
    {
        "id": "step_12_plate",
        "label": "出锅装盘",
        "prompt": "关火，把番茄炒蛋盛入盘中。",
        "amount": "成品番茄炒蛋",
        "heat": "关火",
        "timer": "",
        "warning": "确认已经关火。",
        "what_glasses_checks": "食物从锅转移到盘子，盘中出现成品。",
    },
]
MODE_LABELS = {
    "offline": "离线演示：不接真机，先看完整流程",
    "replay": "素材演示：用图片/视频截图模拟眼镜看到的画面",
    "hardware_video": "视频真机测试：戴眼镜看做菜视频，反馈必须回到眼镜",
    "proxy": "真机演示：连接队友电脑上的真实眼镜后台",
}
STATUS_LABELS = {
    "offline_ready": "离线演示就绪",
    "replay_ready": "素材演示就绪",
    "hardware_video_ready": "视频真机测试就绪",
    "proxy_configured": "已准备连接真机后台",
}
HARDWARE_EVENT_TYPES = {
    "glasses_frame": {
        "state_key": "is_real_glasses_capture",
        "message": "已记录：后端收到眼镜真实画面。",
    },
    "websocket_binary": {
        "state_key": "websocket_binary_received",
        "message": "已记录：眼镜图片/视频帧已通过真实链路回传。",
    },
    "hud_seen": {
        "state_key": "hud_seen_by_user",
        "message": "已记录：眼镜 HUD 字幕已显示。",
    },
    "tts_heard": {
        "state_key": "tts_heard_by_user",
        "message": "已记录：眼镜 TTS 已播报。",
    },
    "physical_button": {
        "state_key": "physical_button_used",
        "message": "已记录：实体键参与了主流程。",
    },
    "demo_done": {
        "state_key": "demo_done_received",
        "message": "已记录：真实链路收到 DEMO_DONE。",
    },
}
RECOMMENDED_VIDEO_SOURCES = [
    {
        "title": "Mixkit - Cook preparing something in a pan",
        "url": "https://mixkit.co/free-stock-video/cook-preparing-something-in-a-pan-43059/",
        "why": "无水印 stock video，锅里翻炒视角，适合先测试锅内识别和 HUD/TTS 回传。",
        "license_note": "Mixkit 页面标注可免费下载；使用前仍建议按页面 license 确认。",
    },
    {
        "title": "Mixkit - Expert cook frying something in a pan",
        "url": "https://mixkit.co/free-stock-video/expert-cook-frying-something-in-a-pan-43060/",
        "why": "近景手部和炒锅画面，适合测试眼镜看屏幕后能否识别翻炒阶段。",
        "license_note": "Mixkit 页面标注可免费下载；使用前仍建议按页面 license 确认。",
    },
    {
        "title": "Pexels - Cooking videos",
        "url": "https://www.pexels.com/search/videos/cooking/",
        "why": "公开视频库，可筛选 hands / cooking / pan，适合找无字幕、无水印素材。",
        "license_note": "Pexels 授权页说明视频可免费使用、可修改、无需署名。",
    },
    {
        "title": "Pixabay - Cooking videos",
        "url": "https://pixabay.com/videos/search/cooking/",
        "why": "公开视频库，素材数量多，适合找不跳步的做饭片段。",
        "license_note": "Pixabay 授权摘要说明内容可免费使用、可修改、无需署名。",
    },
]

VOICE_PRESETS = {
    "boot.ready": {"text": "深圳北理莫斯科大学 AI 眼镜厨房助手已启动。", "hud": "厨房助手启动", "force": True, "level": "system"},
    "network.ok": {"text": "网络连接正常，正在连接厨房智能体服务。", "hud": "网络正常", "force": False, "level": "system"},
    "agent.ready": {"text": "厨房智能体已连接，可以开始做菜演示。", "hud": "智能体已连接", "force": False, "level": "system"},
    "demo.start": {"text": "已进入视频测试模式，请全屏播放第一视角做菜视频，并佩戴眼镜看屏幕。", "hud": "视频测试模式", "force": True, "level": "task"},
    "kitchen.scan": {"text": "正在识别视频画面里的锅、食材、工具和动作。", "hud": "识别视频画面", "force": False, "level": "task"},
    "object.salt.left": {"text": "盐不在当前画面里，请往左手边调料区看。", "hud": "盐在左边", "force": False, "level": "task"},
    "object.salt.found": {"text": "已找到盐，现在加入约半勺。", "hud": "已找到盐", "force": False, "level": "task"},
    "safety.burn_risk": {"text": "可能加热过久，请马上翻炒或关小火。", "hud": "防止糊锅", "force": True, "level": "safety"},
    "step.uncertain": {"text": "我不确定当前步骤，请把锅和手部动作保持在画面中央。", "hud": "重新识别", "force": False, "level": "confirm"},
    "demo.done": {"text": "本次厨房助手演示完成。", "hud": "Demo 完成", "force": False, "level": "system"},
}

BOOT_SEQUENCE_KEYS = ["boot.ready", "network.ok", "agent.ready"]

BACKLOG_FEATURES = [
    {"id": "kitchen_map", "name": "厨房地图", "priority": "A"},
    {"id": "out_of_view_object", "name": "视野外调料提示", "priority": "A"},
    {"id": "step_status", "name": "当前步骤判断", "priority": "A"},
    {"id": "safety_guard", "name": "安全与救场提醒", "priority": "A"},
    {"id": "pause_recovery", "name": "打断后恢复", "priority": "B"},
    {"id": "multi_dish", "name": "多道菜调度", "priority": "B"},
]


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def make_run_id():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"run-{stamp}-{uuid.uuid4().hex[:8]}"


def repo_path(*parts):
    return Path(__file__).resolve().parent.joinpath(*parts)


def create_initial_state(mode, target):
    return {
        "app": APP_NAME,
        "mode": mode,
        "target": target,
        "connection_status": (
            "offline_ready"
            if mode == "offline"
            else "replay_ready"
            if mode == "replay"
            else "hardware_video_ready"
            if mode == "hardware_video"
            else "proxy_configured"
        ),
        "real_backend_phase": "",
        "real_backend_agent_connected": False,
        "real_backend_capture_file": "",
        "real_auto_phase": "",
        "real_auto_running": False,
        "real_auto_paused": False,
        "real_auto_current_step_title": "",
        "real_auto_next_step_title": "",
        "ai_analyzing": False,
        "ai_backend_available": None,
        "last_ai_confidence": None,
        "last_decision_source": None,
        "last_decision": None,
        "last_decision_reason": "",
        "last_step_decision": None,
        "last_timeline_hint": None,
        "timer_hint_only": None,
        "step_decision_events": [],
        "auto_demo_running": False,
        "auto_demo_message": "",
        "run_id": None,
        "current_step": None,
        "current_step_index": -1,
        "manual_confirm": {"value": False, "note": "", "updated_at": None},
        "video_source": {
            "kind": "none",
            "title": "",
            "url": "",
            "notes": "",
            "updated_at": None,
        },
        "auto_model_configured": False,
        "auto_model_message": "当前重点不是电脑自己分析视频，而是眼镜看到视频画面后，真实把 HUD/TTS/按键结果反馈到眼镜硬件。",
        "image": None,
        "image_source": "none",
        "is_real_glasses_capture": False,
        "websocket_binary_received": False,
        "vision_mode": "manual_or_replay",
        "vision_model": None,
        "vision_error": "",
        "demo_mode": "screen_video_test",
        "source_type": None,
        "detected_step": None,
        "confidence": None,
        "evidence": "",
        "objects": [],
        "hud_seen_by_user": False,
        "tts_heard_by_user": False,
        "physical_button_used": False,
        "simulated_button_ok": False,
        "adb_used_to_advance_mainflow": False,
        "demo_done_received": False,
        "hardware_interaction_verified": False,
        "not_real_kitchen_cooking_demo": mode == "hardware_video",
        "summary_saved": False,
        "summary": None,
        "started_at": None,
        "updated_at": now_iso(),
    }


def create_app(mode="offline", target=DEFAULT_TARGET, data_dir=None):
    if mode not in VALID_MODES:
        raise ValueError(f"mode must be one of {sorted(VALID_MODES)}")

    app = Flask(__name__, static_folder="static", static_url_path="/static")
    runs_dir = Path(data_dir) if data_dir else repo_path("demo_runs")
    runs_dir.mkdir(parents=True, exist_ok=True)
    replay_dir = repo_path("replay_samples")
    state = create_initial_state(mode, target)
    events = []

    def add_event(event_type, message, payload=None):
        event = {
            "id": len(events) + 1,
            "at": now_iso(),
            "type": event_type,
            "message": message,
            "payload": payload or {},
        }
        events.append(event)
        state["updated_at"] = event["at"]
        return event

    def active_run_dir():
        if not state["run_id"]:
            return None
        path = runs_dir / state["run_id"]
        path.mkdir(parents=True, exist_ok=True)
        return path

    def public_state():
        hardware_required = [
            state["is_real_glasses_capture"],
            state["websocket_binary_received"],
            state["hud_seen_by_user"],
            state["tts_heard_by_user"],
            state["physical_button_used"],
            state["demo_done_received"],
        ]
        state["hardware_interaction_verified"] = all(hardware_required)
        return {
            **state,
            "kitchen_steps": KITCHEN_STEPS,
            "recipe_name": "番茄炒蛋",
            "audience_pitch": "眼镜看到你正在做哪一步，然后把下一步、火候、时间和安全提醒告诉你。",
            "mode_labels": MODE_LABELS,
            "status_labels": STATUS_LABELS,
            "demo_story": [
                "找一段无字幕、无水印、尽量不跳步的第一人称做菜视频",
                "电脑或平板全屏播放视频，用户戴眼镜看屏幕",
                "眼镜把看到的画面传给 8790 真实后端",
                "后端判断视频里做到哪一步",
                "结果必须回到眼镜：HUD 字幕、TTS 播报、实体键确认",
            ],
            "hardware_checklist": [
                {"key": "is_real_glasses_capture", "label": "后端收到眼镜真实画面", "done": state["is_real_glasses_capture"]},
                {"key": "websocket_binary_received", "label": "图片/视频帧通过真实链路回传", "done": state["websocket_binary_received"]},
                {"key": "hud_seen_by_user", "label": "眼镜 HUD 字幕显示", "done": state["hud_seen_by_user"]},
                {"key": "tts_heard_by_user", "label": "眼镜 TTS 播报", "done": state["tts_heard_by_user"]},
                {"key": "physical_button_used", "label": "实体键参与推进", "done": state["physical_button_used"]},
                {"key": "demo_done_received", "label": "真实链路收到 DEMO_DONE", "done": state["demo_done_received"]},
            ],
            "recommended_video_sources": RECOMMENDED_VIDEO_SOURCES,
            "events_count": len(events),
            "default_console_port": DEFAULT_CONSOLE_PORT,
            "reserved_real_backend_port": RESERVED_REAL_BACKEND_PORT,
            "warning": "这页不能替代眼镜硬件。视频只是厨房现场替代物；验收必须看眼镜是否真实回传画面、显示 HUD、播报 TTS、响应实体键并完成流程。",
            "agentd_notice": "给队友接真机时：眼镜连接 8790，本页面用 8791 展示和控制。",
        }

    def error_response(status, error, message):
        return jsonify({"ok": False, "error": error, "message": message}), status

    def target_api_unavailable(status=502):
        return error_response(
            status,
            "target_api_not_available",
            "当前真机后端没有这个 API，需要后续做 adapter",
        )

    def ensure_run():
        if not state["run_id"]:
            start_demo()
        return active_run_dir()

    def write_summary_files(summary):
        run_dir = active_run_dir()
        if not run_dir:
            raise RuntimeError("run_id is required before saving summary")
        json_path = run_dir / "summary.json"
        md_path = run_dir / "summary.md"
        json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        md_path.write_text(render_summary_markdown(summary), encoding="utf-8")
        return json_path, md_path

    def render_summary_markdown(summary):
        lines = [
            f"# AI Glass Kitchen Console Summary - {summary['run_id']}",
            "",
            f"- run_id: {summary['run_id']}",
            f"- demo_mode: {summary['demo_mode']}",
            f"- hardware_status: {summary['hardware_status']}",
            f"- not_real_glasses_demo: {str(summary['not_real_glasses_demo']).lower()}",
            f"- not_real_kitchen_cooking_demo: {str(summary.get('not_real_kitchen_cooking_demo', False)).lower()}",
            f"- hardware_interaction_verified: {str(summary.get('hardware_interaction_verified', False)).lower()}",
            f"- video_source: {summary.get('video_source', {}).get('title') or summary.get('video_source', {}).get('url') or 'none'}",
            f"- image_source: {summary['image_source']}",
            f"- is_real_glasses_capture: {str(summary['is_real_glasses_capture']).lower()}",
            f"- websocket_binary_received: {str(summary['websocket_binary_received']).lower()}",
            f"- vision_mode: {summary['vision_mode']}",
            f"- objects: {', '.join(summary['objects']) if summary['objects'] else '[]'}",
            f"- hud_seen_by_user: {str(summary['hud_seen_by_user']).lower()}",
            f"- tts_heard_by_user: {str(summary['tts_heard_by_user']).lower()}",
            f"- physical_button_used: {str(summary['physical_button_used']).lower()}",
            f"- adb_used_to_advance_mainflow: {str(summary['adb_used_to_advance_mainflow']).lower()}",
            f"- demo_done_received: {str(summary['demo_done_received']).lower()}",
            f"- final_conclusion: {summary['final_conclusion']}",
            "",
            "## Events",
        ]
        for event in summary["events"]:
            lines.append(f"- {event['at']} [{event['type']}] {event['message']}")
        lines.append("")
        if summary.get("hardware_interaction_verified"):
            lines.append("> 当前 summary 只证明戴眼镜看视频时完成了真实硬件交互测试，不等于已经完成真实厨房做菜验收。")
        else:
            lines.append("> 当前 summary 不能作为真机成功证据。真机成功必须以眼镜实际拍照、HUD、TTS、实体键和 DEMO_DONE 为准。")
        return "\n".join(lines) + "\n"

    def build_summary():
        hardware_interaction_verified = all(
            [
                state["is_real_glasses_capture"],
                state["websocket_binary_received"],
                state["hud_seen_by_user"],
                state["tts_heard_by_user"],
                state["physical_button_used"],
                state["demo_done_received"],
            ]
        )
        if state["mode"] in {"offline", "replay"}:
            hardware_status = "offline"
            final_conclusion = "MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE"
        elif state["mode"] == "hardware_video" and hardware_interaction_verified:
            hardware_status = "hardware_video_interaction_verified"
            final_conclusion = "REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING"
        elif state["mode"] == "hardware_video":
            hardware_status = "hardware_video_not_fully_verified"
            final_conclusion = "MANUAL_DEMO_NOT_TESTED_HARDWARE_VIDEO_INCOMPLETE"
        else:
            hardware_status = "proxy_not_hardware_verified"
            final_conclusion = "MANUAL_DEMO_NOT_TESTED_HARDWARE_PROXY_ONLY"
        return {
            "run_id": state["run_id"],
            "created_at": now_iso(),
            "demo_mode": state["mode"],
            "target": state["target"],
            "hardware_status": hardware_status,
            "not_real_glasses_demo": not hardware_interaction_verified,
            "not_real_kitchen_cooking_demo": state["mode"] == "hardware_video",
            "hardware_interaction_verified": hardware_interaction_verified,
            "video_source": state["video_source"],
            "image_source": state["image_source"],
            "is_real_glasses_capture": state["is_real_glasses_capture"],
            "websocket_binary_received": state["websocket_binary_received"],
            "vision_mode": state["vision_mode"],
            "objects": state["objects"],
            "hud_seen_by_user": state["hud_seen_by_user"],
            "tts_heard_by_user": state["tts_heard_by_user"],
            "physical_button_used": state["physical_button_used"],
            "simulated_button_ok": state["simulated_button_ok"],
            "adb_used_to_advance_mainflow": state["adb_used_to_advance_mainflow"],
            "demo_done_received": state["demo_done_received"],
            "manual_confirm": state["manual_confirm"],
            "current_step": state["current_step"],
            "final_conclusion": final_conclusion,
            "events": list(events),
        }

    def proxy_request(method, target_path):
        if state["mode"] != "proxy":
            return error_response(409, "not_in_proxy_mode", "请先切换到 proxy 模式。")
        base = state["target"].rstrip("/")
        url = f"{base}{target_path}"
        try:
            response = requests.request(
                method,
                url,
                json=request.get_json(silent=True) if method in {"POST", "PUT", "PATCH"} else None,
                params=request.args if method == "GET" else None,
                timeout=2.5,
            )
        except requests.RequestException:
            add_event("proxy_error", f"target API unavailable: {url}")
            return target_api_unavailable(502)
        if response.status_code == 404:
            add_event("proxy_error", f"target API missing: {url}")
            return target_api_unavailable(502)
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            payload = response.json()
        else:
            payload = {"raw": response.text}
        return jsonify({"ok": response.ok, "proxied": True, "target_status": response.status_code, "target": url, "data": payload}), response.status_code

    def real_backend_request(method, target_path, json_body=None, params=None, timeout=5.0):
        base = state["target"].rstrip("/")
        url = f"{base}{target_path}"
        try:
            response = requests.request(method, url, json=json_body, params=params, timeout=timeout)
        except requests.RequestException as exc:
            add_event("real_adapter_error", f"real backend unavailable: {url}", {"error": str(exc)})
            return None, error_response(
                502,
                "real_backend_unavailable",
                "8791 adapter cannot reach the real 8790 demo_backend. Start demo_backend on 0.0.0.0:8790 first.",
            )
        content_type = response.headers.get("content-type", "")
        payload = response.json() if "application/json" in content_type else {"raw": response.text}
        if response.status_code == 404:
            add_event("real_adapter_error", f"real backend API missing: {url}")
            return None, target_api_unavailable(502)
        return {
            "ok": response.ok,
            "target_status": response.status_code,
            "target": url,
            "data": payload,
        }, None

    def real_event_types(real_state):
        return {
            str(event.get("type") or event.get("event") or "")
            for event in real_state.get("events", [])
            if isinstance(event, dict)
        }

    def sync_from_real_backend(real_state):
        if not isinstance(real_state, dict):
            return []

        mapped = []
        real_run_id = real_state.get("run_id")
        if real_run_id != state.get("run_id"):
            for key in [
                "is_real_glasses_capture",
                "websocket_binary_received",
                "hud_seen_by_user",
                "tts_heard_by_user",
                "physical_button_used",
                "demo_done_received",
            ]:
                state[key] = False
            state["image"] = None
            state["image_source"] = "none"
            state["objects"] = []
            state["vision_mode"] = "manual_or_replay"
            state["vision_model"] = None
            state["vision_error"] = ""
            state["current_step"] = None
            state["current_step_index"] = -1
            state["real_auto_phase"] = ""
            state["real_auto_running"] = False
            state["real_auto_paused"] = False
            state["real_auto_current_step_title"] = ""
            state["real_auto_next_step_title"] = ""
            state["ai_analyzing"] = False
            state["ai_backend_available"] = None
            state["last_ai_confidence"] = None
            state["last_decision_source"] = None
            state["last_decision"] = None
            state["last_decision_reason"] = ""
            state["last_step_decision"] = None
            state["last_timeline_hint"] = None
            state["timer_hint_only"] = None
            state["step_decision_events"] = []
            state["run_id"] = real_run_id

        event_types = real_event_types(real_state)
        manual_checks = real_state.get("manual_checks") or {}
        auto_state = real_state.get("auto_observe_v1_6") if isinstance(real_state.get("auto_observe_v1_6"), dict) else {}
        auto_config = auto_state.get("config") if isinstance(auto_state.get("config"), dict) else {}

        state["mode"] = "hardware_video" if state["mode"] != "proxy" else state["mode"]
        state["connection_status"] = "hardware_video_ready" if state["mode"] == "hardware_video" else state["connection_status"]
        state["not_real_kitchen_cooking_demo"] = state["mode"] == "hardware_video"
        state["real_backend_phase"] = real_state.get("phase", "")
        state["real_backend_agent_connected"] = bool(real_state.get("agent_connected"))
        state["real_backend_capture_file"] = real_state.get("capture_file") or ""
        state["demo_mode"] = real_state.get("demo_mode", state.get("demo_mode"))
        state["source_type"] = real_state.get("source_type")
        state["detected_step"] = real_state.get("detected_step")
        state["confidence"] = real_state.get("confidence")
        state["evidence"] = real_state.get("evidence", "")
        state["real_auto_phase"] = auto_state.get("phase", "")
        state["real_auto_running"] = bool(auto_state.get("running"))
        state["real_auto_paused"] = bool(auto_state.get("paused"))
        state["real_auto_current_step_title"] = auto_state.get("current_step_title", "") or auto_state.get("current_step_id", "")
        steps = auto_state.get("recipe_steps") if isinstance(auto_state.get("recipe_steps"), list) else []
        current_auto_index = auto_state.get("current_step_index")
        next_step = steps[current_auto_index + 1] if isinstance(current_auto_index, int) and current_auto_index + 1 < len(steps) else None
        state["real_auto_next_step_title"] = (next_step or {}).get("title", "") or (next_step or {}).get("step_id", "")
        state["ai_analyzing"] = bool(auto_state.get("ai_analyzing"))
        state["ai_backend_available"] = auto_state.get("ai_backend_available")
        state["last_ai_confidence"] = auto_state.get("last_ai_confidence")
        state["last_decision_source"] = auto_state.get("last_decision_source")
        state["last_decision"] = auto_state.get("last_decision")
        state["last_decision_reason"] = auto_state.get("last_decision_reason") or ""
        state["last_step_decision"] = auto_state.get("last_step_decision")
        state["last_timeline_hint"] = auto_state.get("last_timeline_hint")
        state["timer_hint_only"] = auto_config.get("timer_hint_only")
        auto_events = auto_state.get("events") if isinstance(auto_state.get("events"), list) else []
        top_events = real_state.get("events") if isinstance(real_state.get("events"), list) else []
        step_events = [
            item
            for item in [*auto_events, *top_events]
            if isinstance(item, dict) and str(item.get("event") or item.get("type") or "") == "STEP_DECISION"
        ]
        state["step_decision_events"] = step_events[-8:]

        if real_run_id:
            state["run_id"] = real_run_id
            active_run_dir()
        if real_state.get("vision_mode"):
            state["vision_mode"] = real_state["vision_mode"]
        state["vision_model"] = real_state.get("vision_model")
        state["vision_error"] = real_state.get("vision_error", "")
        if isinstance(real_state.get("objects"), list):
            state["objects"] = real_state["objects"]
        if real_state.get("capture_file"):
            state["image"] = {
                "filename": Path(real_state["capture_file"]).name,
                "path": real_state["capture_file"],
                "content_type": "image/jpeg",
            }
            state["image_source"] = "glasses_capture"

        current_step = real_state.get("current_step")
        if isinstance(current_step, int):
            step_index = current_step - 1 if current_step > 0 else 0
            state["current_step_index"] = max(0, min(step_index, len(KITCHEN_STEPS) - 1))
            state["current_step"] = KITCHEN_STEPS[state["current_step_index"]]["id"]

        event_mappings = [
            ("CAPTURE_OK", "is_real_glasses_capture", "glasses_frame"),
            ("CAPTURE_SAVED", "is_real_glasses_capture", "glasses_frame"),
            ("CAPTURE_BINARY_RECEIVED", "websocket_binary_received", "websocket_binary"),
            ("DISPLAY_OK", "hud_seen_by_user", "hud_seen"),
            ("SPEAK_OK", "tts_heard_by_user", "tts_heard"),
            ("BUTTON_OK", "physical_button_used", "physical_button"),
            ("DEMO_DONE", "demo_done_received", "demo_done"),
        ]
        for event_type, state_key, checklist_key in event_mappings:
            if event_type in event_types and not state[state_key]:
                state[state_key] = True
                mapped.append({"real_event": event_type, "state_key": state_key, "checklist_key": checklist_key})

        manual_mappings = [
            ("real_capture", "is_real_glasses_capture", "glasses_frame"),
            ("saw_hud", "hud_seen_by_user", "hud_seen"),
            ("heard_tts", "tts_heard_by_user", "tts_heard"),
            ("pressed_button", "physical_button_used", "physical_button"),
        ]
        for check_key, state_key, checklist_key in manual_mappings:
            if manual_checks.get(check_key) and not state[state_key]:
                state[state_key] = True
                mapped.append({"manual_check": check_key, "state_key": state_key, "checklist_key": checklist_key})

        if real_state.get("phase") == "DEMO_DONE" and not state["demo_done_received"]:
            state["demo_done_received"] = True
            mapped.append({"real_phase": "DEMO_DONE", "state_key": "demo_done_received", "checklist_key": "demo_done"})

        if mapped:
            add_event("real_adapter_sync", "8791 synced hardware evidence from real 8790 events.", {"mapped": mapped})
        return mapped

    def fetch_and_sync_real_state():
        result, error = real_backend_request("GET", "/api/state", params=request.args if request.method == "GET" else None)
        if error:
            return None, error
        real_state = result["data"].get("state", result["data"])
        mapped = sync_from_real_backend(real_state)
        return {**result, "real_state": real_state, "mapped": mapped}, None

    def sync_real_state_direct():
        try:
            response = requests.get(f"{state['target'].rstrip('/')}/api/state", timeout=5.0)
            if response.ok:
                real_state = response.json()
                sync_from_real_backend(real_state)
                return real_state
        except requests.RequestException as exc:
            state["auto_demo_message"] = f"读取 8790 状态失败: {exc}"
        return None

    def run_auto_real_demo(delay_seconds):
        state["auto_demo_running"] = True
        state["auto_demo_message"] = f"倒计时 {delay_seconds} 秒，请切到全屏做菜视频。"
        add_event("real_auto_demo_started", state["auto_demo_message"], {"delay_seconds": delay_seconds})
        try:
            time.sleep(delay_seconds)
            base = state["target"].rstrip("/")
            state["auto_demo_message"] = "正在让眼镜拍照..."
            start_response = requests.post(f"{base}/api/start", json={}, timeout=10.0)
            if not start_response.ok:
                state["auto_demo_message"] = f"拍照启动失败: HTTP {start_response.status_code} {start_response.text}"
                add_event("real_auto_demo_error", state["auto_demo_message"])
                return

            real_state = None
            for _ in range(30):
                time.sleep(1)
                real_state = sync_real_state_direct()
                if real_state and real_state.get("phase") == "RECOGNITION_PENDING":
                    break
            if not real_state or real_state.get("phase") != "RECOGNITION_PENDING":
                state["auto_demo_message"] = "等待眼镜照片回传超时。"
                add_event("real_auto_demo_error", state["auto_demo_message"])
                return

            state["auto_demo_message"] = "照片已回传，正在调用千问识别..."
            recog_response = requests.post(f"{base}/api/confirm_recognition", json={}, timeout=70.0)
            sync_real_state_direct()
            if not recog_response.ok:
                state["auto_demo_message"] = f"千问识别未通过: {recog_response.text or '请看模型错误原因'}"
                add_event("real_auto_demo_error", state["auto_demo_message"])
                return

            state["auto_demo_message"] = "千问识别通过，请看眼镜 HUD / 听 TTS，然后按实体键。"
            add_event("real_auto_demo_ok", state["auto_demo_message"])
        finally:
            state["auto_demo_running"] = False

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "ok": True,
                "app": APP_NAME,
                "mode": state["mode"],
                "target": state["target"],
                "default_console_port": DEFAULT_CONSOLE_PORT,
                "reserved_real_backend_port": RESERVED_REAL_BACKEND_PORT,
                "not_real_glasses_demo": True,
            }
        )

    @app.get("/api/state")
    def get_state():
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/mode")
    def set_mode():
        body = request.get_json(silent=True) or {}
        next_mode = body.get("mode")
        if next_mode not in VALID_MODES:
            return error_response(400, "invalid_mode", "mode 必须是 offline / replay / proxy。")
        state["mode"] = next_mode
        if body.get("target"):
            state["target"] = body["target"]
        state["connection_status"] = (
            "offline_ready"
            if next_mode == "offline"
            else "replay_ready"
            if next_mode == "replay"
            else "hardware_video_ready"
            if next_mode == "hardware_video"
            else "proxy_configured"
        )
        state["not_real_kitchen_cooking_demo"] = next_mode == "hardware_video"
        add_event("mode_changed", f"mode changed to {next_mode}", {"target": state["target"]})
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/start_demo")
    def start_demo():
        events.clear()
        state.update(create_initial_state(state["mode"], state["target"]))
        state["run_id"] = make_run_id()
        state["started_at"] = now_iso()
        state["current_step_index"] = 0
        state["current_step"] = KITCHEN_STEPS[0]["id"]
        active_run_dir()
        add_event("run_started", "番茄炒蛋演示开始：先准备食材。", {"run_id": state["run_id"], "mode": state["mode"]})
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/load_replay_image")
    def load_replay_image():
        ensure_run()
        run_dir = active_run_dir()
        source_label = "sample"
        if "image" in request.files:
            uploaded = request.files["image"]
            filename = secure_filename(uploaded.filename or "replay-image")
            if not filename:
                filename = "replay-image"
            dest = run_dir / filename
            uploaded.save(dest)
            source_label = "uploaded_replay"
        else:
            body = request.get_json(silent=True) or {}
            filename = secure_filename(body.get("filename") or "kitchen-counter-sample.svg")
            src = replay_dir / filename
            if not src.exists():
                return error_response(404, "replay_image_not_found", "replay_samples 中没有找到指定图片。")
            dest = run_dir / src.name
            dest.write_bytes(src.read_bytes())
        state["mode"] = "replay"
        state["connection_status"] = "replay_ready"
        state["image"] = {"filename": dest.name, "path": str(dest), "content_type": mimetypes.guess_type(dest.name)[0] or "application/octet-stream"}
        state["image_source"] = source_label
        state["is_real_glasses_capture"] = False
        state["objects"] = ["sample_pan", "sample_vegetables"] if dest.suffix.lower() == ".svg" else []
        add_event("replay_image_loaded", "已加载演示素材；这张图不是眼镜真机拍摄。", {"filename": dest.name})
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/video_source")
    def set_video_source():
        ensure_run()
        body = request.get_json(silent=True) or {}
        kind = body.get("kind") or "url"
        if kind not in {"url", "local_file", "stock_page", "none"}:
            return error_response(400, "invalid_video_source_kind", "kind 必须是 url / local_file / stock_page / none。")
        state["mode"] = "hardware_video"
        state["connection_status"] = "hardware_video_ready"
        state["not_real_kitchen_cooking_demo"] = True
        state["video_source"] = {
            "kind": kind,
            "title": str(body.get("title", "")).strip(),
            "url": str(body.get("url", "")).strip(),
            "notes": str(body.get("notes", "")).strip(),
            "updated_at": now_iso(),
        }
        add_event(
            "video_source_set",
            "已记录测试视频素材；视频只是厨房现场替代物，验收仍以眼镜硬件反馈为准。",
            state["video_source"],
        )
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/hardware_event")
    def hardware_event():
        ensure_run()
        body = request.get_json(silent=True) or {}
        event_type = body.get("event_type")
        if event_type not in HARDWARE_EVENT_TYPES:
            return error_response(400, "invalid_hardware_event", "event_type 不在可记录的硬件事件中。")
        event_def = HARDWARE_EVENT_TYPES[event_type]
        state[event_def["state_key"]] = True
        state["mode"] = "hardware_video" if state["mode"] != "proxy" else state["mode"]
        state["connection_status"] = "hardware_video_ready" if state["mode"] == "hardware_video" else state["connection_status"]
        note = str(body.get("note", "")).strip()
        payload = {"event_type": event_type, "note": note, "state_key": event_def["state_key"]}
        add_event("hardware_event", event_def["message"] if not note else f"{event_def['message']} {note}", payload)
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/manual_confirm")
    def manual_confirm():
        ensure_run()
        body = request.get_json(silent=True) or {}
        value = bool(body.get("value", True))
        note = str(body.get("note", "")).strip()
        state["manual_confirm"] = {"value": value, "note": note, "updated_at": now_iso()}
        add_event("manual_confirm", "已记录人工确认：这一步可以继续。", state["manual_confirm"])
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/send_step")
    def send_step():
        ensure_run()
        body = request.get_json(silent=True) or {}
        step = body.get("step")
        if step:
            ids = [item["id"] for item in KITCHEN_STEPS]
            if step not in ids:
                return error_response(400, "invalid_step", "step 不在番茄炒蛋流程中。")
            state["current_step_index"] = ids.index(step)
        else:
            state["current_step_index"] = min(state["current_step_index"] + 1, len(KITCHEN_STEPS) - 1)
        state["current_step"] = KITCHEN_STEPS[state["current_step_index"]]["id"]
        step_label = KITCHEN_STEPS[state["current_step_index"]]["label"]
        add_event("step_sent", f"当前步骤切换到：{step_label}", {"step": state["current_step"]})
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/simulate_button")
    def simulate_button():
        ensure_run()
        button = (request.get_json(silent=True) or {}).get("button", "BUTTON_OK")
        state["simulated_button_ok"] = button == "BUTTON_OK"
        state["physical_button_used"] = False
        add_event("button_simulated", f"已模拟眼镜确认键 {button}；这还不等于真实按键验收。", {"button": button})
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/demo_done")
    def demo_done():
        ensure_run()
        state["demo_done_received"] = True
        add_event("demo_done", "演示流程已结束；当前仍不能判定真机成功。")
        return jsonify({"ok": True, "state": public_state()})

    @app.post("/api/save_summary")
    def save_summary():
        ensure_run()
        summary = build_summary()
        write_summary_files(summary)
        state["summary"] = summary
        state["summary_saved"] = True
        add_event("summary_saved", "演示记录已保存，结论仍是未做真机验收。")
        return jsonify({"ok": True, "summary": summary, "state": public_state()})

    @app.post("/api/reset")
    def reset():
        events.clear()
        state.update(create_initial_state(state["mode"], state["target"]))
        add_event("reset", "演示状态已重置。")
        return jsonify({"ok": True, "state": public_state()})

    @app.get("/api/events")
    def get_events():
        return jsonify({"ok": True, "events": events})

    @app.get("/api/runs")
    def list_runs():
        result = []
        for path in sorted(runs_dir.iterdir(), reverse=True):
            if not path.is_dir():
                continue
            summary_path = path / "summary.json"
            summary = {}
            if summary_path.exists():
                try:
                    summary = json.loads(summary_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    summary = {}
            result.append(
                {
                    "run_id": path.name,
                    "summary_path": str(path / "summary.md") if (path / "summary.md").exists() else None,
                    "has_image": any(item.name != "summary.md" and item.name != "summary.json" for item in path.iterdir()),
                    "demo_mode": summary.get("demo_mode"),
                    "final_conclusion": summary.get("final_conclusion"),
                    "is_real_glasses_capture": bool(summary.get("is_real_glasses_capture")),
                    "updated_at": datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
                }
            )
        return jsonify({"ok": True, "runs": result})

    @app.get("/api/runs/<run_id>/summary")
    def get_run_summary(run_id):
        safe_id = secure_filename(run_id)
        if safe_id != run_id:
            return error_response(400, "invalid_run_id", "run_id 不合法。")
        md_path = runs_dir / run_id / "summary.md"
        json_path = runs_dir / run_id / "summary.json"
        if not md_path.exists():
            return error_response(404, "summary_not_found", "没有找到该 run 的 summary。")
        summary = json.loads(json_path.read_text(encoding="utf-8")) if json_path.exists() else None
        return jsonify({"ok": True, "run_id": run_id, "summary": summary, "summary_markdown": md_path.read_text(encoding="utf-8")})

    @app.get("/api/runs/<run_id>/image")
    def get_run_image(run_id):
        safe_id = secure_filename(run_id)
        if safe_id != run_id:
            return error_response(400, "invalid_run_id", "run_id 不合法。")
        run_dir = runs_dir / run_id
        if not run_dir.exists():
            return error_response(404, "run_not_found", "没有找到该 run。")
        for item in run_dir.iterdir():
            if item.name not in {"summary.md", "summary.json"} and item.is_file():
                return send_file(item, mimetype=mimetypes.guess_type(item.name)[0])
        return error_response(404, "image_not_found", "该 run 没有图片。")

    @app.get("/api/real/state")
    def real_state():
        result, error = fetch_and_sync_real_state()
        if error:
            return error
        return jsonify({"ok": True, "adapted": True, "target": result["target"], "real_state": result["real_state"], "mapped": result["mapped"], "state": public_state()})

    @app.post("/api/real/start_demo")
    def real_start_demo():
        result, error = real_backend_request("POST", "/api/start", json_body=request.get_json(silent=True) or {})
        if error:
            return error
        if not result["ok"]:
            message = result["data"].get("raw") if isinstance(result["data"], dict) else ""
            return jsonify({"ok": False, "adapted": True, "error": "real_backend_rejected", "message": message or f"8790 returned HTTP {result['target_status']}", "state": public_state()}), result["target_status"]
        real_state = result["data"].get("state", result["data"])
        mapped = sync_from_real_backend(real_state)
        add_event("real_start_demo", "8791 requested real 8790 demo start.", {"target": result["target"]})
        return jsonify({"ok": result["ok"], "adapted": True, "target": result["target"], "real_state": real_state, "mapped": mapped, "state": public_state()}), result["target_status"]

    @app.post("/api/real/auto_demo")
    def real_auto_demo():
        if state["auto_demo_running"]:
            return error_response(409, "auto_demo_already_running", "自动 Demo 正在运行，请等待当前流程结束。")
        body = request.get_json(silent=True) or {}
        delay_seconds = int(body.get("delay_seconds", 8))
        delay_seconds = max(3, min(delay_seconds, 30))
        worker = threading.Thread(target=run_auto_real_demo, args=(delay_seconds,), daemon=True)
        worker.start()
        return jsonify({"ok": True, "state": public_state(), "message": f"已启动 {delay_seconds} 秒倒计时自动拍照识别。"})

    @app.post("/api/real/manual_confirm")
    def real_manual_confirm():
        result, error = real_backend_request("POST", "/api/confirm_recognition", json_body=request.get_json(silent=True) or {})
        if error:
            return error
        if not result["ok"]:
            message = result["data"].get("raw") if isinstance(result["data"], dict) else ""
            latest, latest_error = fetch_and_sync_real_state()
            if latest_error:
                latest = {"real_state": {}, "mapped": []}
            return jsonify(
                {
                    "ok": False,
                    "adapted": True,
                    "error": "real_backend_rejected",
                    "message": message or f"8790 returned HTTP {result['target_status']}",
                    "real_state": latest["real_state"],
                    "state": public_state(),
                }
            ), result["target_status"]
        real_state = result["data"].get("state", result["data"])
        mapped = sync_from_real_backend(real_state)
        add_event("real_manual_confirm", "8791 requested real 8790 manual_confirm flow.", {"target": result["target"]})
        return jsonify({"ok": result["ok"], "adapted": True, "target": result["target"], "real_state": real_state, "mapped": mapped, "state": public_state()}), result["target_status"]

    @app.get("/api/real/events")
    def real_events():
        result, error = fetch_and_sync_real_state()
        if error:
            return error
        return jsonify({"ok": True, "adapted": True, "target": result["target"], "events": result["real_state"].get("events", []), "mapped": result["mapped"], "state": public_state()})

    @app.post("/api/real/send_step")
    def real_send_step():
        result, error = fetch_and_sync_real_state()
        if error:
            return error
        return jsonify(
            {
                "ok": False,
                "adapted": True,
                "error": "real_backend_step_selection_not_supported",
                "message": "8790 real backend does not support arbitrary step selection from 8791. Use start -> manual_confirm -> real glasses BUTTON_OK.",
                "real_state": result["real_state"],
                "state": public_state(),
            }
        ), 409

    @app.post("/api/real/demo_done")
    def real_demo_done():
        result, error = fetch_and_sync_real_state()
        if error:
            return error
        real_state = result["real_state"]
        if real_state.get("phase") != "DEMO_DONE" and "DEMO_DONE" not in real_event_types(real_state):
            return jsonify(
                {
                    "ok": False,
                    "adapted": True,
                    "error": "real_demo_done_not_received",
                    "message": "8791 will not fake DEMO_DONE. It is marked only after 8790/agentd reports real DEMO_DONE.",
                    "real_state": real_state,
                    "state": public_state(),
                }
            ), 409
        return jsonify({"ok": True, "adapted": True, "target": result["target"], "real_state": real_state, "mapped": result["mapped"], "state": public_state()})

    @app.get("/api/real/capture")
    def real_capture():
        base = state["target"].rstrip("/")
        url = f"{base}/api/capture"
        try:
            response = requests.get(url, timeout=10.0)
        except requests.RequestException:
            return error_response(502, "real_capture_unavailable", "8791 cannot reach 8790 /api/capture.")
        if response.status_code == 404:
            return error_response(404, "real_capture_not_ready", "8790 has no capture image yet.")
        if not response.ok:
            return error_response(502, "real_capture_unavailable", f"8790 /api/capture returned HTTP {response.status_code}.")
        return Response(response.content, mimetype=response.headers.get("content-type", "image/jpeg"))

    def send_real_tts(payload):
        base = state["target"].rstrip("/")
        try:
            response = requests.post(f"{base}/api/tts", json=payload, timeout=20.0)
        except requests.RequestException as exc:
            return {
                "ok": False,
                "sent_to_glasses": False,
                "backend": "agentd_ws_unavailable",
                "error": str(exc),
                **payload,
            }, 502
        data = response.json() if "application/json" in response.headers.get("content-type", "") else {"error": response.text}
        return data, response.status_code

    @app.get("/api/v1/glasses/tts/presets")
    def api_tts_presets():
        presets = [{**value, "event_key": key} for key, value in VOICE_PRESETS.items()]
        return jsonify({"ok": True, "presets": presets})

    @app.post("/api/v1/glasses/tts")
    def api_tts():
        body = request.get_json(silent=True) or {}
        event_key = body.get("event_key")
        preset = dict(VOICE_PRESETS.get(event_key, {})) if event_key else {}
        text = body.get("text") or preset.get("text", "")
        payload = {
            **preset,
            **body,
            "event_key": event_key or body.get("event_key", "custom"),
            "text": text,
            "force": bool(body.get("force", preset.get("force", False))),
        }
        data, status = send_real_tts(payload)
        add_event("tts_api", f"TTS {payload['event_key']} sent_to_glasses={data.get('sent_to_glasses')}", data)
        return jsonify(data), status

    @app.post("/api/v1/glasses/tts/boot_sequence")
    def api_tts_boot_sequence():
        results = []
        status = 200
        for key in BOOT_SEQUENCE_KEYS:
            payload = {**VOICE_PRESETS[key], "event_key": key}
            data, item_status = send_real_tts(payload)
            results.append(data)
            if item_status >= 400:
                status = item_status
                break
        return jsonify({"ok": status < 400, "results": results, "sent_to_glasses": all(item.get("sent_to_glasses") for item in results)}), status

    @app.get("/api/v1/kitchen/map")
    def api_kitchen_map():
        return jsonify({
            "ok": True,
            "items": {
                "salt": {"label": "盐", "direction": "left", "area": "左手边调料区"},
                "soy_sauce": {"label": "生抽", "direction": "right", "area": "右手边调料区"},
                "spatula": {"label": "锅铲", "direction": "right", "area": "锅右侧"},
                "plate": {"label": "盘子", "direction": "front", "area": "前方台面"},
            },
        })

    @app.post("/api/v1/kitchen/object_guidance")
    def api_object_guidance():
        body = request.get_json(silent=True) or {}
        required = body.get("required_object", "salt")
        objects = {str(item).lower() for item in body.get("current_objects", [])}
        in_view = required in objects or required == "盐" and "盐" in objects
        result = {
            "ok": True,
            "required_object": required,
            "in_view": in_view,
            "direction": "current_view" if in_view else "left",
            "hud_text": "已找到盐" if in_view else "盐在左边",
            "tts_text": "已找到盐，现在加入约半勺。" if in_view else "盐不在当前画面里，请往左手边调料区看。",
            "tts_event_key": "object.salt.found" if in_view else "object.salt.left",
        }
        if body.get("speak", True):
            tts_data, _ = send_real_tts({"event_key": result["tts_event_key"], "text": result["tts_text"], "force": False})
            result["tts"] = tts_data
        return jsonify(result)

    @app.get("/api/v1/backlog/features")
    def api_backlog_features():
        return jsonify({"ok": True, "features": BACKLOG_FEATURES})

    @app.post("/api/v1/backlog/step_status")
    def api_backlog_step_status():
        body = request.get_json(silent=True) or {}
        return jsonify({
            "ok": True,
            "current_status": "需要找盐" if "salt" not in body.get("current_objects", []) else "可以加盐",
            "confidence": 0.82,
            "hud_text": "盐在左边",
            "tts_text": "盐不在当前画面里，请往左手边调料区看。",
            "tts_event_key": "object.salt.left",
        })

    @app.post("/api/v1/backlog/safety_check")
    def api_backlog_safety_check():
        body = request.get_json(silent=True) or {}
        elapsed = int(body.get("elapsed_seconds", 0))
        risk = elapsed >= 120 or bool(set(body.get("visual_signals", [])).intersection({"颜色变深", "锅底发干", "长时间没翻炒"}))
        result = {
            "ok": True,
            "level": "safety" if risk else "normal",
            "risk": "可能糊锅" if risk else "",
            "hud_text": "防止糊锅" if risk else "状态正常",
            "tts_text": "可能加热过久，请马上翻炒或关小火。" if risk else "当前状态正常，请继续当前步骤。",
            "tts_event_key": "safety.burn_risk" if risk else "custom",
            "force_tts": risk,
        }
        if body.get("speak", risk):
            tts_data, _ = send_real_tts({"event_key": result["tts_event_key"], "text": result["tts_text"], "force": risk})
            result["tts"] = tts_data
        return jsonify(result)

    @app.post("/api/v1/backlog/recovery")
    def api_backlog_recovery():
        body = request.get_json(silent=True) or {}
        step = body.get("previous_step", "番茄翻炒")
        return jsonify({"ok": True, "resume_step": step, "hud_text": f"恢复：{step}", "tts_text": f"你刚才正在{step}，请先确认锅底状态，再继续。"})

    @app.post("/api/v1/backlog/multidish")
    def api_backlog_multidish():
        return jsonify({"ok": True, "next_focus": "番茄炒蛋", "hud_text": "先处理：番茄炒蛋", "tts_text": "现在先看番茄炒蛋，继续当前锅里的步骤。"})

    return app


def parse_args():
    parser = argparse.ArgumentParser(description="AI 眼镜厨房助手 Web 控制台 V0")
    parser.add_argument("--mode", choices=sorted(VALID_MODES), default="offline")
    parser.add_argument("--target", default=DEFAULT_TARGET)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_CONSOLE_PORT)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    app = create_app(mode=args.mode, target=args.target)
    app.run(host=args.host, port=args.port, debug=False)
