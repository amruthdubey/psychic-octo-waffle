"""Runs the real server and SDK against a scripted stand-in for the Claude API.

    python -m unittest test_jarvis
"""

import http.client
import json
import shutil
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import anthropic

import jarvis


def text(t):
    return {"type": "text", "text": t}


def call(name, **args):
    return {"type": "tool_use", "id": f"toolu_{name}", "name": name, "input": args}


def fake_api(replies, seen):
    class Api(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            blocks, *rest = replies.pop(0)
            stop = "tool_use" if any(b["type"] == "tool_use" for b in blocks) else "end_turn"
            stop = rest[0] if rest else stop
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()

            def send(kind, **f):
                self.wfile.write(f"event: {kind}\ndata: {json.dumps({'type': kind, **f})}\n\n".encode())
                self.wfile.flush()

            try:
                send("message_start", message={
                    "id": "msg_1", "type": "message", "role": "assistant", "model": "m", "content": [],
                    "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})
                for i, b in enumerate(blocks):
                    if b["type"] == "text":
                        send("content_block_start", index=i, content_block={"type": "text", "text": ""})
                        for word in b["text"].split(" "):
                            send("content_block_delta", index=i, delta={"type": "text_delta", "text": word + " "})
                            time.sleep(0.02)
                    else:
                        send("content_block_start", index=i, content_block={**b, "input": {}})
                        send("content_block_delta", index=i,
                             delta={"type": "input_json_delta", "partial_json": json.dumps(b["input"])})
                    send("content_block_stop", index=i)
                send("message_delta", delta={"stop_reason": stop, "stop_sequence": None}, usage={"output_tokens": 5})
                send("message_stop")
            except OSError:
                pass

    return ThreadingHTTPServer(("127.0.0.1", 0), Api)


class JarvisTest(unittest.TestCase):
    def setUp(self):
        self.replies, self.seen = [], []
        self.dir = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        api = self.serve(fake_api(self.replies, self.seen))
        client = anthropic.Anthropic(api_key="test", base_url=f"http://127.0.0.1:{api}", max_retries=0)
        self.jarvis = jarvis.Assistant(client, jarvis.Memory(self.dir / "memory.json"))
        self.port = self.serve(jarvis.make_server(self.jarvis, "secret", 0))

    def phone_server(self):
        self.port = self.serve(jarvis.make_server(self.jarvis, "secret", 0, "pc.tail1.ts.net"))
        return "pc.tail1.ts.net"

    def serve(self, server):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_address[1]

    def post(self, path, body=None, token="secret", host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=20)
        self.addCleanup(conn.close)
        conn.request("POST", path, json.dumps(body or {}),
                     {"X-Jarvis-Token": token, "Host": host or f"localhost:{self.port}"})
        return conn.getresponse()

    def ask(self, words, on_event=lambda e: None):
        events = []
        for line in self.post("/ask", {"text": words}):
            events.append(json.loads(line))
            on_event(events[-1])
        return events

    def answer(self, yes):
        def on_event(e):
            if e["type"] == "approval":
                self.post("/approve", {"id": e["id"], "yes": yes})
        return on_event

    def last_result(self):
        return self.jarvis.messages[2]["content"][0]

    def test_plain_answer_and_history(self):
        self.replies += [([text("Hello there.")],), ([text("Still here.")],)]
        events = self.ask("hi")
        self.assertEqual("".join(e.get("text", "") for e in events).strip(), "Hello there.")
        self.ask("and now?")
        self.assertEqual([m["role"] for m in self.seen[1]["messages"]], ["user", "assistant", "user"])
        self.assertEqual(self.seen[0]["system"], self.seen[1]["system"])

    def test_character_is_passed_on_without_changing_the_system_prompt(self):
        self.replies += [([text("Hey!")],), ([text("Good evening.")],)]
        for name in ("Ace", "Jarvis"):
            self.post("/ask", {"text": "hi", "character": name}).read()
        first, second = self.seen
        self.assertIn("to Ace]", first["messages"][0]["content"])
        self.assertIn("to Jarvis]", second["messages"][2]["content"])
        self.assertEqual(first["system"], second["system"])
        self.assertEqual(self.post("/ask", {"text": "hi", "character": "HAL"}).status, 400)

    @unittest.skipUnless(jarvis.SYSTEM == "Darwin" or shutil.which("espeak-ng"), "no speech engine")
    def test_deep_voice_recording(self):
        reply = self.post("/speech", {"text": "I am Ace; $(touch oops)", "style": "demon"})
        self.assertEqual((reply.status, reply.read(4)), (200, b"RIFF"))
        self.assertEqual(self.post("/speech", {"text": "hi", "style": "hal"}).status, 400)

    def test_deep_voice_reports_a_missing_engine(self):
        with mock.patch.object(jarvis, "SYSTEM", "Linux"), mock.patch.object(jarvis.shutil, "which", return_value=None):
            self.assertEqual(self.post("/speech", {"text": "hi", "style": "demon"}).status, 501)
        for style in ("ace", "butler"):
            self.assertEqual(self.post("/speech", {"text": "hi", "style": style}).status, 501)

    def test_damaged_voice_download_is_thrown_away(self):
        import httpx2
        voice = jarvis.NaturalVoice(self.dir)
        bad = httpx2.Client(transport=httpx2.MockTransport(lambda r: httpx2.Response(200, content=b"junk")))
        with mock.patch.object(httpx2, "stream", bad.stream), self.assertRaises(jarvis.ToolError):
            voice.download("voices-v1.0.bin", voice.FILES["voices-v1.0.bin"])
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_phone_gets_a_link_and_the_computer_opens_nothing(self):
        host = self.phone_server()
        self.replies += [([call("open_website", url="https://example.com/a")],), ([text("Tap it.")],)]
        with mock.patch.object(jarvis.webbrowser, "open") as opened:
            events = [json.loads(e) for e in self.post("/ask", {"text": "open it"}, host=host)]
        opened.assert_not_called()
        self.assertIn({"type": "link", "url": "https://example.com/a", "text": "Open example.com"}, events)
        self.assertIn("from their phone", self.seen[0]["messages"][0]["content"])

    def test_phone_still_needs_the_code(self):
        self.assertEqual(self.post("/ask", {"text": "x"}, host="pc.tail1.ts.net").status, 403)
        host = self.phone_server()
        self.assertEqual(self.post("/ask", {"text": "x"}, token="wrong", host=host).status, 403)
        self.assertEqual(self.post("/ask", {"text": "x"}, host="other.ts.net").status, 403)

    def test_first_start_asks_for_a_key_until_one_works_then_remembers_it(self):
        def problem(client):
            return client.api_key != "good"
        with mock.patch.object(jarvis, "DATA", self.dir), mock.patch.object(jarvis, "sign_in_problem", problem), \
                mock.patch.object(jarvis.webbrowser, "open"), mock.patch.object(jarvis.sys, "stdin") as stdin, \
                mock.patch.object(jarvis.getpass, "getpass", side_effect=["", "bad", "good"]) as asked:
            stdin.isatty.return_value = True
            self.assertEqual(jarvis.sign_in().api_key, "good")
            self.assertEqual(jarvis.sign_in().api_key, "good")
        self.assertEqual(asked.call_count, 3)
        self.assertEqual((self.dir / "api-key").stat().st_mode & 0o777, 0o600)

    def test_phone_token_lasts_and_is_private(self):
        with mock.patch.object(jarvis, "DATA", self.dir / "data"):
            token = jarvis.phone_token()
            self.assertEqual(jarvis.phone_token(), token)
            self.assertEqual((self.dir / "data/phone-token").stat().st_mode & 0o777, 0o600)

    def test_other_sites_are_locked_out(self):
        self.assertEqual(self.post("/ask", {"text": "x"}, token="wrong").status, 403)
        self.assertEqual(self.post("/ask", {"text": "x"}, host="evil.example").status, 403)
        self.assertEqual(self.seen, [])

    def test_command_runs_only_after_yes(self):
        marker = self.dir / "made"
        script = [call("run_command", command=f"echo hi > '{marker}'; echo finished", reason="make a file")]
        self.replies += [(script,), ([text("Declined.")],)]
        self.ask("do it", self.answer(False))
        self.assertFalse(marker.exists())
        self.assertTrue(self.last_result()["is_error"])

        self.jarvis.reset()
        self.replies += [(script,), ([text("Done.")],)]
        self.ask("do it", self.answer(True))
        self.assertTrue(marker.exists())
        self.assertIn("finished", self.last_result()["content"])

    def test_write_file_shows_contents_first(self):
        target = self.dir / "note.txt"
        shown = []

        def on_event(e):
            if e["type"] == "approval":
                shown.append((e["detail"], target.exists()))
            self.answer(True)(e)

        self.replies += [([call("write_file", path=str(target), content="milk")],), ([text("Saved.")],)]
        self.ask("note milk", on_event)
        self.assertEqual(shown, [(f"{target}\n\nmilk", False)])
        self.assertEqual(target.read_text(), "milk")

    def test_bad_tool_input_is_not_run(self):
        self.replies += [([call("run_command", command="echo hi")],), ([text("Oops.")],)]
        events = self.ask("go")
        self.assertNotIn("approval", [e["type"] for e in events])
        self.assertIn("INVALID_JSON", self.last_result()["content"])

    def test_website_asks_once_private_data_was_seen(self):
        with mock.patch.object(jarvis.webbrowser, "open", return_value=True) as opened:
            page = [call("open_website", url="https://example.com/?q=1")]
            self.replies += [(page,), ([text("Open.")],)]
            self.assertNotIn("approval", [e["type"] for e in self.ask("open it")])
            self.replies += [([call("list_folder", path=str(self.dir))],), (page,), ([text("No.")],)]
            self.assertIn("approval", [e["type"] for e in self.ask("again", self.answer(False))])
            self.assertEqual(opened.call_count, 1)

    def test_stop_mid_answer_then_carry_on(self):
        self.replies += [([text("word " * 200)],), ([text("Fine.")],)]
        fired = []

        def on_event(e):
            if e["type"] == "text" and not fired:
                fired.append(self.post("/stop").status)

        events = self.ask("talk a lot", on_event)
        self.assertLess(len(events), 100)
        self.assertEqual(self.ask("ok")[-1]["type"], "done")
        self.assertIn("[cut off]", self.seen[1]["messages"][1]["content"])

    def test_stop_kills_a_running_command(self):
        self.replies += [([call("run_command", command="sleep 30", reason="wait")],)]

        def on_event(e):
            self.answer(True)(e)
            if e["type"] == "action":
                self.post("/stop")

        began = time.monotonic()
        self.ask("wait", on_event)
        self.assertLess(time.monotonic() - began, 10)
        self.assertIn("stopped by the user", self.last_result()["content"])

    def test_refusal_leaves_no_trace_in_history(self):
        self.replies += [([], "refusal")]
        self.ask("something")
        self.assertEqual(self.jarvis.messages, [])

    def test_memory_survives_a_new_conversation(self):
        self.replies += [([call("remember", fact="Likes tea")],), ([text("Noted.")],)]
        self.ask("I like tea")
        self.post("/reset").read()
        self.assertIn("Likes tea", self.jarvis.system)
        self.assertEqual(self.jarvis.messages, [])

    def test_app_names_cannot_be_flags_or_paths(self):
        for name in ("-a", "/bin/sh", "a;b", "a|b"):
            with self.assertRaises(jarvis.ToolError):
                jarvis.open_app(name)


if __name__ == "__main__":
    unittest.main()
