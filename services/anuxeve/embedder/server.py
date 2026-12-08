"""Private, offline multilingual E5 inference for the Updates public corpus."""
import json
import os
import re
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
from sentence_transformers import SentenceTransformer

model_path = Path(os.environ["ANUXEVE_EMBED_MODEL_PATH"]).resolve(strict=True)
model_id = os.environ["ANUXEVE_UPDATES_EMBED_MODEL"]
if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", model_id) or not model_path.is_dir():
    raise SystemExit("An approved local model directory and revision ID are required.")
if not (model_path / "model.safetensors").is_file():
    raise SystemExit("Require a local safetensors checkpoint.")
model = SentenceTransformer(
    str(model_path), device="cpu", local_files_only=True, trust_remote_code=False,
    model_kwargs={"use_safetensors": True},
)
if model.get_sentence_embedding_dimension() != 384:
    raise SystemExit("Expected a 384-dimensional multilingual E5 checkpoint.")
model.max_seq_length = min(model.max_seq_length, 512)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(8)
        super().setup()

    def log_message(self, *_):
        pass  # Do not log content or inference requests.

    def reply(self, status, body):
        data = json.dumps(body, allow_nan=False, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/embed" or self.headers.get_content_type() != "application/json":
            self.reply(404, {"error": "unavailable"})
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 1 <= n <= 700_000:
                self.reply(413, {"error": "invalid request size"})
                return
            request = json.loads(self.rfile.read(n))
            texts = request["inputs"]
            if request.get("model") != model_id or not isinstance(texts, list) or not 1 <= len(texts) <= 16:
                raise ValueError
            if any(not isinstance(x, str) or not 1 <= len(x) <= 9020
                   or not x.startswith(("query: ", "passage: ")) for x in texts):
                raise ValueError
        except (ValueError, KeyError, TypeError, socket.timeout):
            self.reply(400, {"error": "invalid embedding request"})
            return
        try:
            vectors = model.encode(
                texts, batch_size=8, normalize_embeddings=True, show_progress_bar=False
            ).tolist()
            self.reply(200, {"model": model_id, "vectors": vectors})
        except (ValueError, RuntimeError):
            self.reply(503, {"error": "embedding unavailable"})


if __name__ == "__main__":
    host = "127.0.0.1"
    port = int(os.environ.get("ANUXEVE_EMBED_PORT", "8171"))
    HTTPServer((host, port), Handler).serve_forever()
