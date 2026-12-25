#!/usr/bin/env python3
"""A stand-in for api.anthropic.com on this machine: checks the request, then calls a tool, then answers.

python3 tools/fake_claude.py [PORT] [STATUS] [TIMES] [GO]

STATUS other than 200 answers with that error, the first TIMES requests or else always.
A stream stops after its first piece until the file GO exists.
"""
import json, os, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
STATUS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
TIMES = int(sys.argv[3]) if len(sys.argv) > 3 else None
GO = sys.argv[4] if len(sys.argv) > 4 else None
seen = 0
CALL = [
    {"type": "thinking", "thinking": "", "signature": "c2ln"},
    {"type": "tool_use", "id": "toolu_1", "name": "weather", "input": {"city": "Sibiu"}},
]


class Fake(BaseHTTPRequestHandler):
    def do_POST(self):
        global seen
        seen += 1
        status = STATUS if TIMES is None or seen <= TIMES else 200
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert self.path == "/v1/messages", self.path
        assert self.headers["x-api-key"] and self.headers["anthropic-version"]
        assert body["max_tokens"] > 0 and body["messages"][0]["role"] == "user"
        turns = body["messages"]
        if body.get("stream") and status == 200:
            return self.stream(body["model"])
        if status != 200:
            out = {"type": "error", "error": {"type": "overloaded_error", "message": "made-up error"}, "request_id": "req_fake"}
        else:
            if len(turns) == 1:
                content, stop = CALL, "tool_use"
            else:
                assert turns[1] == {"role": "assistant", "content": CALL}, "the assistant turn changed on its way back"
                result = turns[2]["content"][0]
                assert result["tool_use_id"] == "toolu_1"
                content, stop = [{"type": "text", "text": "The tool says: " + result["content"]}], "end_turn"
            out = {"id": "msg_fake", "type": "message", "role": "assistant", "model": body["model"], "content": content,
                   "stop_reason": stop, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
        data = json.dumps(out).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("request-id", "req_fake")
        if status != 200:
            self.send_header("retry-after", "1.5")
        self.end_headers()
        self.wfile.write(data)

    def stream(self, model):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("request-id", "req_fake")
        self.send_header("Connection", "close")
        self.end_headers()
        usage = {"input_tokens": 1, "output_tokens": 1}
        self.event({"type": "message_start", "message": {"id": "msg_fake", "type": "message", "role": "assistant", "model": model,
                                                         "content": [], "stop_reason": None, "usage": usage}})
        self.event({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}})
        for number, text in enumerate(["The first piece", " and the ", "last one."]):
            while number == 1 and GO and not os.path.exists(GO):
                time.sleep(0.05)
            self.event({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}})
        self.event({"type": "content_block_stop", "index": 0})
        self.event({"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 7}})
        self.event({"type": "message_stop"})
        self.close_connection = True

    def event(self, data):
        self.wfile.write(f"event: {data['type']}\ndata: {json.dumps(data)}\n\n".encode())
        self.wfile.flush()

    def log_message(self, *args):
        pass


HTTPServer(("127.0.0.1", PORT), Fake).serve_forever()
