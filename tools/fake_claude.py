#!/usr/bin/env python3
"""A stand-in for api.anthropic.com on this machine: checks the request, then calls a tool, then answers.

python3 tools/fake_claude.py [PORT] [STATUS] [TIMES] [GO]

STATUS other than 200 answers with that error, the first TIMES requests or else always.
A stream stops after its first piece until the file GO exists.
"""
import email, json, os, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
STATUS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
TIMES = int(sys.argv[3]) if len(sys.argv) > 3 else None
GO = sys.argv[4] if len(sys.argv) > 4 else None
seen = asked = 0
batch = []
CALL = [
    {"type": "thinking", "thinking": "", "signature": "c2ln"},
    {"type": "tool_use", "id": "toolu_1", "name": "weather", "input": {"city": "Sibiu"}},
]


class Fake(BaseHTTPRequestHandler):
    def do_GET(self):
        self.around()

    def do_DELETE(self):
        self.around()

    def around(self):
        """The endpoints that examples/review.blood uses. The batch is done the second time it is asked for."""
        global batch, asked
        assert self.headers["x-api-key"] and self.headers["anthropic-version"]
        data = self.rfile.read(int(self.headers["Content-Length"] or 0))
        what = f"{self.command} {self.path}"
        answer = {"id": "msg_fake", "type": "message", "role": "assistant", "model": "m", "stop_reason": "end_turn",
                  "content": [{"type": "text", "text": '{"stars":4,"liked":["the view","the waiters"]}'}], "usage": {}}
        state = {"id": "msgbatch_1", "processing_status": "in_progress", "request_counts": {"processing": 1}}
        if what == "GET /v1/models/claude-haiku-5-5":
            out = {"id": "claude-haiku-5-5", "type": "model", "max_input_tokens": 1000000, "capabilities": {}}
        elif what == "POST /v1/messages/count_tokens":
            assert set(json.loads(data)) == {"model", "messages"}, data
            out = {"input_tokens": 21}
        elif what == "POST /v1/messages/batches":
            batch = json.loads(data)["requests"]
            assert batch[0]["params"]["output_config"]["format"]["type"] == "json_schema"
            out = state
        elif what == "GET /v1/messages/batches/msgbatch_1":
            asked += 1
            out = {**state, "processing_status": "ended" if asked > 1 else "in_progress"}
        elif what == "GET /v1/messages/batches/msgbatch_1/results":
            lines = [{"custom_id": one["custom_id"], "result": {"type": "succeeded", "message": answer}} for one in batch]
            return self.send("\n".join(json.dumps(line) for line in lines).encode())
        elif what == "POST /v1/files":
            # Python's own reader of forms has to understand ours.
            form = email.message_from_bytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + data)
            fields = {part.get_param("name", header="content-disposition"): part for part in form.get_payload()}
            assert fields["expires_in_seconds"].get_payload() == "3600", data
            assert fields["file"].get_filename() == "review.txt" and fields["file"].get_content_type() == "text/plain"
            assert fields["file"].get_payload(decode=True) == b"Lovely room, and the bread is worth the trip. We'll be back.", data
            out = {"id": "file_1", "type": "file", "filename": "review.txt", "downloadable": False, "expires_at": None}
        elif what in ("DELETE /v1/files/file_1", "DELETE /v1/messages/batches/msgbatch_1"):
            out = {"id": "x", "type": "deleted"}
        else:
            raise AssertionError(what)
        self.send(json.dumps(out).encode())

    def send(self, data):
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        global seen
        if self.path != "/v1/messages":
            return self.around()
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
            if "output_config" in body:
                assert turns[0]["content"][0]["source"] == {"type": "file", "file_id": "file_1"}
                content, stop = [{"type": "text", "text": '{"stars":5,"liked":["the bread"]}'}], "end_turn"
            elif {"type": "memory_20250818", "name": "memory"} in body.get("tools", []):
                content, stop = self.notes(turns)
            elif {"type": "bash_20250124", "name": "bash"} in body.get("tools", []):
                content, stop = self.code(turns)
            elif len(turns) == 1:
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

    def notes(self, turns):
        """Looks into the memory, writes something down if it is empty, and says what it found."""
        def ask(**order):
            return [{"type": "tool_use", "id": f"toolu_{len(turns)}", "name": "memory", "input": order}], "tool_use"
        if len(turns) == 1:
            return ask(command="view", path="/memories")
        result = turns[-1]["content"][0]
        assert not result["is_error"], result
        if "\t/memories/tea.txt" in result["content"]:
            return ask(command="view", path="/memories/tea.txt")
        if "with line numbers" in result["content"]:
            return [{"type": "text", "text": "I remember: " + result["content"].split("\t")[-1]}], "end_turn"
        if "created" in result["content"]:
            return [{"type": "text", "text": "Noted."}], "end_turn"
        return ask(command="create", path="/memories/tea.txt", file_text="likes tea\n")

    def code(self, turns):
        """Writes a script and runs it, and says how that went."""
        def ask(name, **order):
            return [{"type": "tool_use", "id": f"toolu_{len(turns)}", "name": name, "input": order}], "tool_use"
        if len(turns) == 1:
            return ask("str_replace_based_edit_tool", command="create", path="hello.sh", file_text="echo hello from $1\n")
        result = turns[-1]["content"][0]
        if result["is_error"]:
            return [{"type": "text", "text": "I stopped: " + result["content"]}], "end_turn"
        if "created" in result["content"]:
            return ask("bash", command="sh hello.sh \x1b[8mbash")
        return [{"type": "text", "text": "It says: " + result["content"]}], "end_turn"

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
