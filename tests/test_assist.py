"""Local AI helper (pssd.assist): hardware parsing, model picks, runtime calls, review, Claude prompt. Offline."""

import datetime as dt
import io
import json
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

from pssd.assist import catalogue as cat
from pssd.assist import handoff, hardware, review, runtime
from pssd.assist import __main__ as cli
from pssd.assist.hardware import GPU, Hardware

TODAY = dt.date(2026, 12, 15)


def hw(ram, gpu=None, vendor="nvidia", unified=False):
    return Hardware("Windows", "11", "amd64", "cpu", 8, ram, [GPU("gpu", gpu, vendor, unified)] if gpu else [])


def raw(repo, total_b, arch="qwen35", pipe="", downloads=1000, updated="2026-11-01"):
    return {"id": repo, "gguf": {"total": int(total_b * 1e9), "architecture": arch, "context_length": 32768},
            "downloads": downloads, "lastModified": updated + "T00:00:00Z", "pipeline_tag": pipe}


class HardwareParsing(unittest.TestCase):
    def test_nvidia_smi(self):
        gpus = hardware.parse_nvidia_smi("NVIDIA GeForce RTX 3060, 12288\nNVIDIA RTX A4000, 16376\n")
        self.assertEqual([g.name for g in gpus], ["NVIDIA GeForce RTX 3060", "NVIDIA RTX A4000"])
        self.assertAlmostEqual(gpus[0].vram_gb, 12.0)

    def test_rocm_smi(self):
        out = json.dumps({"card0": {"Card series": "Radeon RX 7900 XTX", "VRAM Total Memory (B)": str(24 * 2**30)}})
        g = hardware.parse_rocm_smi(out)[0]
        self.assertEqual((g.vendor, round(g.vram_gb)), ("amd", 24))

    def test_windows_video_skips_virtual_adapters(self):
        out = json.dumps([{"Name": "Microsoft Basic Display Adapter", "Mem": 0},
                          {"Name": "AMD Radeon RX 6700 XT", "Mem": 12 * 2**30}])
        gpus = hardware.parse_windows_video(out)
        self.assertEqual([(g.vendor, round(g.vram_gb)) for g in gpus], [("amd", 12)])

    def test_detect_runs_here(self):
        h = hardware.detect()
        self.assertGreater(h.ram_gb, 0)
        self.assertIn("RAM", h.summary())


class Catalogue(unittest.TestCase):
    def test_normalise_filters_and_dedupes(self):
        models = cat.normalise([
            raw("unsloth/Qwen3.5-9B-GGUF", 9, downloads=3_000_000),
            raw("lmstudio-community/Qwen3.5-9B-GGUF", 9, downloads=600_000),
            raw("unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF", 30.5),             # coder: not for this
            raw("unsloth/Z-Image-Turbo-GGUF", 6, arch="lumina2", pipe="text-to-image"),
            raw("ggml-org/embeddinggemma-300M-GGUF", 0.3, arch="gemma-embedding"),
            raw("unsloth/gemma-4-26B-A4B-it-GGUF", 25.2, arch="gemma4", pipe="image-text-to-text"),
            raw("ggml-org/gpt-oss-20b-GGUF", 20.9, arch="gpt-oss"),
        ])
        by = {m.name: m for m in models}
        self.assertEqual(set(by), {"Qwen3.5-9B", "gemma-4-26B-A4B-it", "gpt-oss-20b"})
        self.assertEqual(by["Qwen3.5-9B"].repo, "lmstudio-community/Qwen3.5-9B-GGUF")   # curated uploader wins
        self.assertEqual(by["Qwen3.5-9B"].downloads, 3_000_000)
        self.assertEqual(by["gemma-4-26B-A4B-it"].active_b, 4.0)
        self.assertTrue(by["gpt-oss-20b"].moe)
        self.assertEqual(by["Qwen3.5-9B"].ollama_tag, "hf.co/lmstudio-community/Qwen3.5-9B-GGUF:Q4_K_M")
        self.assertEqual(by["Qwen3.5-9B"].lmstudio_key, "lmstudio-community/Qwen3.5-9B-GGUF@q4_k_m")

    def test_snapshot_is_valid(self):
        date, models = cat._load(cat.SNAPSHOT)
        self.assertGreater(len(models), 10)
        dt.date.fromisoformat(date)

    def test_picks_fit_the_machine(self):
        _, models = cat._load(cat.SNAPSHOT)
        for h in (hw(8), hw(16), hw(32, 12), hw(64, 24), hw(16, 16, "apple", True), hw(64, 64, "apple", True)):
            b = cat.budget(h)
            picks = cat.recommend(h, models, today=TODAY)
            self.assertTrue(picks, b.label)
            for m, where in picks:
                need = m.size_gb * 1.15 + 0.5
                self.assertLessEqual(need, b.gpu_gb + b.ram_gb, (b.label, m.name))
                if where == "cpu":
                    self.assertLessEqual(m.active_b, 9)

    def test_bigger_machine_gets_bigger_model(self):
        _, models = cat._load(cat.SNAPSHOT)
        small = cat.recommend(hw(8), models, today=TODAY)[0][0]
        big = cat.recommend(hw(64, 24), models, today=TODAY)[0][0]
        self.assertGreater(big.size_gb, small.size_gb)

    def test_prefer_medical(self):
        _, models = cat._load(cat.SNAPSHOT)
        if not any(m.medical for m in models):
            self.skipTest("no medical model in the snapshot")
        top = cat.recommend(hw(64, 24), models, prefer="medical", today=TODAY)[0][0]
        self.assertTrue(top.medical)

    def test_load_falls_back_without_network(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"XDG_CACHE_HOME": d}):
            def offline():
                raise OSError("no network")
            date, models, src = cat.load(fetch=offline)
            self.assertIn("snapshot", src)
            self.assertTrue(models)
            # a successful refresh is cached and reused
            date, models, src = cat.load(fetch=lambda: [raw("lmstudio-community/Tiny-1B-GGUF", 1)])
            self.assertEqual((src, [m.name for m in models]), ("refreshed", ["Tiny-1B"]))
            date, models, src = cat.load(fetch=offline)
            self.assertEqual(src, "cache")


class FakeServer:
    """An OpenAI-compatible server that also answers Ollama's /api/tags."""

    def __init__(self, reply="## Checks\nNone found"):
        self.requests = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, obj):
                body = json.dumps(obj).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/api/tags":
                    self._send({"models": [{"name": "qwen3.5:9b"}]})
                elif self.path == "/v1/models":
                    self._send({"data": [{"id": "qwen3.5-9b"}]})
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_POST(self):
                n = int(self.headers.get("content-length", 0))
                outer.requests.append(json.loads(self.rfile.read(n)))
                self._send({"choices": [{"message": {"content": "<think>hmm</think>" + reply}}]})

        self.httpd = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()


class RuntimeAndReview(unittest.TestCase):
    def setUp(self):
        self.srv = FakeServer()
        self.addCleanup(self.srv.close)

    def test_probe_and_pick(self):
        with mock.patch.dict(os.environ, {"OLLAMA_HOST": self.srv.url, "LMSTUDIO_URL": "http://127.0.0.1:9"}):
            rts = runtime.probe_all()
        oll = rts[0]
        self.assertTrue(oll.running)
        self.assertEqual(oll.models, ["qwen3.5:9b"])
        self.assertFalse(rts[1].running)
        self.assertIs(runtime.pick(rts), oll)
        self.assertTrue(runtime.has_model(oll, "qwen3.5:9b"))

    def test_review_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "reports").mkdir()
            (root / "reports" / "latest.md").write_text("# Weekly report\nSimulator fails its FAERS check.")
            (root / "data" / "loop").mkdir(parents=True)
            (root / "data" / "loop" / "agenda.json").write_text(json.dumps({"sim-faers-check": {
                "id": "sim-faers-check", "status": "open", "priority": "medium", "title": "Simulator fails",
                "why": "Calibrate"}}))
            be = {"kind": "local", "base_url": self.srv.url + "/v1", "model": "qwen3.5:9b"}
            note, path = review.review(be, root=root, today="2026-12-15", save=False)
        self.assertIsNone(path)
        self.assertIn("Model: qwen3.5:9b", note)
        self.assertIn("## Checks", note)
        self.assertNotIn("<think>", note)
        sent = self.srv.requests[-1]["messages"][-1]["content"]
        self.assertIn("Simulator fails its FAERS check", sent)
        self.assertIn("sim-faers-check", sent)
        self.assertIn("faers_drug_screen", sent)

    def test_ensure_running_uses_installed_model(self):
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.dict(os.environ, {"OLLAMA_HOST": self.srv.url, "LMSTUDIO_URL": "http://127.0.0.1:9"}), \
                mock.patch.object(cli, "STATE", Path(d) / "state.json"), redirect_stdout(io.StringIO()):
            be = cli.ensure_running(None, None, yes=False)
            self.assertEqual((be["runtime"], be["model"]), ("ollama", "qwen3.5:9b"))
            self.assertEqual(json.loads((Path(d) / "state.json").read_text())["model"], "qwen3.5:9b")

    def test_no_app_installed(self):
        none = [runtime.Runtime("ollama", "Ollama", "http://127.0.0.1:9", None),
                runtime.Runtime("lmstudio", "LM Studio", "http://127.0.0.1:9", None)]
        out = io.StringIO()
        with mock.patch.object(runtime, "probe_all", return_value=none), redirect_stdout(out):
            self.assertIsNone(cli.ensure_running(None, None, yes=True))
        self.assertIn("ollama.com/download", out.getvalue())


class Handoff(unittest.TestCase):
    def test_prompt_has_agenda_rules_and_review(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "data" / "loop").mkdir(parents=True)
            (root / "data" / "loop" / "agenda.json").write_text(json.dumps({
                "a": {"id": "a", "status": "open", "priority": "low", "title": "Low thing", "why": ""},
                "b": {"id": "b", "status": "open", "priority": "high", "title": "High thing", "why": ""},
                "c": {"id": "c", "status": "closed", "priority": "high", "title": "Done thing", "why": ""}}))
            (root / "reports" / "assist").mkdir(parents=True)
            (root / "reports" / "assist" / "review-2026-12-15.md").write_text("## Checks\nNone found")
            text = handoff.build(root=root, task="Do X")
        self.assertLess(text.index("High thing"), text.index("Low thing"))
        self.assertNotIn("Done thing", text)
        self.assertIn("> ## Checks", text)
        self.assertIn("**Your task:** Do X", text)
        self.assertIn("never push to main", text)

    def test_cli_models_offline(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"XDG_CACHE_HOME": d}), \
                mock.patch.object(cat, "fetch_hf", side_effect=OSError("offline")), redirect_stdout(out):
            self.assertEqual(cli.main(["models", "--top", "2"]), 0)
        self.assertIn("Recommended:", out.getvalue())


if __name__ == "__main__":
    unittest.main()
