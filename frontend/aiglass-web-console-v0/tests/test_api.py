import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code
        self.ok = 200 <= status_code < 400
        self.headers = {"content-type": "application/json"}
        self.text = json.dumps(payload)

    def json(self):
        return self._payload


class ConsoleApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = server.create_app(
            mode="offline",
            target="http://127.0.0.1:8790",
            data_dir=Path(self.tmp.name) / "demo_runs",
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_health_reports_console_port_and_real_backend_port(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        body = response.get_json()

        self.assertTrue(body["ok"])
        self.assertEqual(body["default_console_port"], 8791)
        self.assertEqual(body["reserved_real_backend_port"], 8790)
        self.assertEqual(body["mode"], "offline")

    def test_state_uses_full_tomato_egg_recipe_flow_in_plain_language(self):
        response = self.client.get("/api/state")
        self.assertEqual(response.status_code, 200)
        state = response.get_json()["state"]
        steps = state["kitchen_steps"]

        self.assertEqual(len(steps), 12)
        self.assertEqual(steps[0]["label"], "准备食材")
        self.assertEqual(steps[-1]["label"], "出锅装盘")
        self.assertIn("眼镜看到", state["audience_pitch"])
        self.assertIn("番茄炒蛋", state["recipe_name"])
        self.assertIn("离线演示", state["mode_labels"]["offline"])
        self.assertIn("视频真机测试", state["mode_labels"]["hardware_video"])
        self.assertEqual(len(state["hardware_checklist"]), 6)
        self.assertNotIn("proxy adapter", state["auto_model_message"])

    def test_offline_demo_summary_is_marked_not_real_hardware(self):
        start = self.client.post("/api/start_demo", json={})
        run_id = start.get_json()["state"]["run_id"]

        self.client.post("/api/manual_confirm", json={"value": True, "note": "人工确认食材"})
        self.client.post("/api/send_step", json={"step": "step_05_heat_pan_oil"})
        self.client.post("/api/simulate_button", json={"button": "BUTTON_OK"})
        self.client.post("/api/demo_done", json={})
        saved = self.client.post("/api/save_summary", json={})

        self.assertEqual(saved.status_code, 200)
        body = saved.get_json()
        summary = body["summary"]
        self.assertEqual(summary["run_id"], run_id)
        self.assertEqual(summary["demo_mode"], "offline")
        self.assertTrue(summary["not_real_glasses_demo"])
        self.assertEqual(summary["hardware_status"], "offline")
        self.assertEqual(summary["final_conclusion"], "MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE")
        forbidden_success = "MANUAL_DEMO_" + "OK"
        self.assertNotIn(forbidden_success, json.dumps(summary, ensure_ascii=False))

        summary_file = Path(self.tmp.name) / "demo_runs" / run_id / "summary.md"
        self.assertTrue(summary_file.exists())
        self.assertNotIn(forbidden_success, summary_file.read_text(encoding="utf-8"))

    def test_proxy_real_endpoint_does_not_fake_missing_target_api(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:9"})
        response = self.client.post("/api/real/start_demo", json={})

        self.assertIn(response.status_code, {502, 504})
        body = response.get_json()
        self.assertFalse(body["ok"])
        self.assertEqual(body["error"], "real_backend_unavailable")
        self.assertRegex(body["message"], re.compile("8790|adapter", re.IGNORECASE))

    def test_real_start_demo_maps_to_current_8790_start_endpoint(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        payload = {"ok": True, "state": {"run_id": "20260706_000001", "phase": "CAPTURING", "events": [{"type": "START_KITCHEN_DEMO"}]}}

        with patch("server.requests.request", return_value=FakeResponse(payload)) as mocked:
            response = self.client.post("/api/real/start_demo", json={})

        self.assertEqual(response.status_code, 200)
        mocked.assert_called_once()
        self.assertEqual(mocked.call_args.args[:2], ("POST", "http://127.0.0.1:8790/api/start"))
        body = response.get_json()
        self.assertTrue(body["adapted"])
        self.assertEqual(body["state"]["run_id"], "20260706_000001")

    def test_real_manual_confirm_maps_to_current_8790_confirm_recognition_endpoint(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        payload = {
            "ok": True,
            "state": {
                "run_id": "20260706_000002",
                "vision_mode": "manual_confirm",
                "objects": ["番茄", "鸡蛋"],
                "events": [{"type": "DISPLAY_OK"}, {"type": "SPEAK_OK"}],
            },
        }

        with patch("server.requests.request", return_value=FakeResponse(payload)) as mocked:
            response = self.client.post("/api/real/manual_confirm", json={"note": "ok"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mocked.call_args.args[:2], ("POST", "http://127.0.0.1:8790/api/confirm_recognition"))
        state = response.get_json()["state"]
        self.assertEqual(state["vision_mode"], "manual_confirm")
        self.assertTrue(state["hud_seen_by_user"])
        self.assertTrue(state["tts_heard_by_user"])

    def test_real_events_reads_8790_state_and_maps_hardware_evidence(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        payload = {
            "ok": True,
            "state": {
                "run_id": "20260706_000003",
                "phase": "DEMO_DONE",
                "current_step": 3,
                "capture_file": "C:/demo_runs/20260706_000003/capture_step1.jpg",
                "events": [
                    {"event": "CAPTURE_BINARY_RECEIVED"},
                    {"event": "CAPTURE_SAVED"},
                    {"event": "DISPLAY_OK"},
                    {"event": "SPEAK_OK"},
                    {"event": "BUTTON_OK"},
                    {"event": "DEMO_DONE"},
                ],
            },
        }

        with patch("server.requests.request", return_value=FakeResponse(payload)) as mocked:
            response = self.client.get("/api/real/events")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mocked.call_args.args[:2], ("GET", "http://127.0.0.1:8790/api/state"))
        state = response.get_json()["state"]
        self.assertTrue(state["is_real_glasses_capture"])
        self.assertTrue(state["websocket_binary_received"])
        self.assertTrue(state["hud_seen_by_user"])
        self.assertTrue(state["tts_heard_by_user"])
        self.assertTrue(state["physical_button_used"])
        self.assertTrue(state["demo_done_received"])
        self.assertEqual(state["current_step"], "step_03_cut_tomato")

    def test_real_send_step_does_not_fake_unsupported_8790_step_selection(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        payload = {"ok": True, "state": {"run_id": "20260706_000004", "phase": "WAIT_BUTTON", "events": []}}

        with patch("server.requests.request", return_value=FakeResponse(payload)):
            response = self.client.post("/api/real/send_step", json={"step": "step_02_wash_tomato"})

        self.assertEqual(response.status_code, 409)
        body = response.get_json()
        self.assertFalse(body["ok"])
        self.assertEqual(body["error"], "real_backend_step_selection_not_supported")

    def test_real_demo_done_is_only_accepted_after_8790_reports_it(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        not_done = {"ok": True, "state": {"run_id": "20260706_000005", "phase": "WAIT_BUTTON", "events": []}}

        with patch("server.requests.request", return_value=FakeResponse(not_done)):
            response = self.client.post("/api/real/demo_done", json={})

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.get_json()["error"], "real_demo_done_not_received")

        done = {"ok": True, "state": {"run_id": "20260706_000005", "phase": "DEMO_DONE", "events": [{"type": "DEMO_DONE"}]}}
        with patch("server.requests.request", return_value=FakeResponse(done)):
            response = self.client.post("/api/real/demo_done", json={})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["state"]["demo_done_received"])

    def test_runs_list_exposes_saved_summary_without_large_assets(self):
        self.client.post("/api/start_demo", json={})
        self.client.post("/api/demo_done", json={})
        self.client.post("/api/save_summary", json={})

        response = self.client.get("/api/runs")
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(len(body["runs"]), 1)
        self.assertIn("summary_path", body["runs"][0])
        self.assertFalse(body["runs"][0]["is_real_glasses_capture"])

    def test_hardware_video_summary_requires_real_hardware_feedback(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        self.client.post("/api/start_demo", json={})
        self.client.post(
            "/api/video_source",
            json={
                "kind": "stock_page",
                "title": "Mixkit cooking pan test",
                "url": "https://mixkit.co/free-stock-video/cook-preparing-something-in-a-pan-43059/",
                "notes": "戴眼镜看屏幕播放的视频。",
            },
        )
        saved = self.client.post("/api/save_summary", json={})

        summary = saved.get_json()["summary"]
        self.assertEqual(summary["demo_mode"], "hardware_video")
        self.assertEqual(summary["hardware_status"], "hardware_video_not_fully_verified")
        self.assertEqual(summary["final_conclusion"], "MANUAL_DEMO_NOT_TESTED_HARDWARE_VIDEO_INCOMPLETE")
        self.assertFalse(summary["hardware_interaction_verified"])
        self.assertTrue(summary["not_real_glasses_demo"])
        self.assertTrue(summary["not_real_kitchen_cooking_demo"])
        self.assertEqual(summary["video_source"]["title"], "Mixkit cooking pan test")

    def test_hardware_video_summary_marks_verified_only_after_all_hardware_events(self):
        self.client.post("/api/mode", json={"mode": "hardware_video", "target": "http://127.0.0.1:8790"})
        self.client.post("/api/start_demo", json={})
        for event_type in [
            "glasses_frame",
            "websocket_binary",
            "hud_seen",
            "tts_heard",
            "physical_button",
            "demo_done",
        ]:
            response = self.client.post("/api/hardware_event", json={"event_type": event_type})
            self.assertEqual(response.status_code, 200)

        saved = self.client.post("/api/save_summary", json={})
        summary = saved.get_json()["summary"]
        self.assertEqual(summary["hardware_status"], "hardware_video_interaction_verified")
        self.assertEqual(summary["final_conclusion"], "REAL_GLASSES_VIDEO_TEST_VERIFIED_NOT_REAL_COOKING")
        self.assertTrue(summary["hardware_interaction_verified"])
        self.assertFalse(summary["not_real_glasses_demo"])
        self.assertTrue(summary["not_real_kitchen_cooking_demo"])
        self.assertTrue(summary["is_real_glasses_capture"])
        self.assertTrue(summary["websocket_binary_received"])
        self.assertTrue(summary["hud_seen_by_user"])
        self.assertTrue(summary["tts_heard_by_user"])
        self.assertTrue(summary["physical_button_used"])


if __name__ == "__main__":
    unittest.main()
