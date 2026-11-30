"""Local demonstration server for the OpenAI-compatible hosted client."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeOpenAIHandler(BaseHTTPRequestHandler):
    def parse_request(self):
        parsed = super().parse_request()
        if parsed:
            print(self.requestline, flush=True)
        return parsed

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        request_body = self.rfile.read(content_length)
        if self.path != "/v1/chat/completions":
            self._send_json(404, {"error": "not found"})
            return
        if self.headers.get("Authorization") != "Bearer demo-key":
            self._send_json(401, {"error": "unauthorized"})
            return
        try:
            payload = json.loads(request_body.decode("utf-8"))
            model_name = payload["model"]
        except (ValueError, KeyError, TypeError):
            self._send_json(400, {"error": "invalid request"})
            return
        self._send_json(
            200,
            {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": f"Fake completion for model {model_name}",
                        }
                    }
                ]
            },
        )

    def _send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9100), FakeOpenAIHandler)
    print("Fake OpenAI-compatible server listening on http://127.0.0.1:9100", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
