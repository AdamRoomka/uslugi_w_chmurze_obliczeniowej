import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from rules import decide, order
from version import VERSION


class Handler(BaseHTTPRequestHandler):
    def respond(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.respond(200, {"apiVersion": VERSION})
        else:
            self.respond(404, {"error": "Nieznana trasa"})

    def do_POST(self):
        if self.path != "/decide":
            self.respond(404, {"error": "Nieznana trasa"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError("Rozmiar danych musi wynosić od 1 do 16384 bajtów")
            payload = order(json.loads(self.rfile.read(length)))
        except (ValueError, UnicodeError) as error:
            self.respond(400, {"error": str(error)})
            return
        self.respond(200, {"apiVersion": VERSION, **decide(payload)})


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
