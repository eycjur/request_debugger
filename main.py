import base64
import json
import time
from typing import Tuple

from fastapi import FastAPI, Request, Response

app = FastAPI()

def is_textual(content_type: str) -> bool:
    if not content_type:
        return False
    ct = content_type.lower()
    return (
        ct.startswith("text/") or
        "json" in ct or
        "xml" in ct or
        "yaml" in ct or
        "csv" in ct or
        "javascript" in ct
    )

def encode_body_for_log(body: bytes, content_type: str) -> Tuple[str, str]:
    # テキスト系はUTF-8で素直に出力。非テキストはbase64。
    if is_textual(content_type):
        return "text", body.decode("utf-8", "replace")
    else:
        return "base64", base64.b64encode(body).decode("ascii")

@app.get("/healthz")
async def healthz():
    return {"ok": True}

@app.api_route("/{path:path}", methods=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS"])
async def sink(req: Request, path: str):
    method = req.method
    body = await req.body()
    headers = dict(req.headers)

    ct = headers.get("content-type", "")
    mode, body_repr = encode_body_for_log(body, ct)

    # 受信時点で全量ログ出力（上流送信はしない）
    rec = {
        "ts": time.time(),
        "severity": "ERROR",
        "request": {
            "method": method,
            "path": "/" + path,
            "query": req.url.query,
            "client_ip": (req.client.host if req.client else None),
            "headers": headers,
            "body_mode": mode,   # "text" or "base64"
            "body_len": len(body),
            "body": body_repr,   # 全量
        },
    }
    print(json.dumps(rec, ensure_ascii=False))

    return Response(
        content=json.dumps(rec["request"], indent=2, ensure_ascii=False),
        media_type="application/json",
        status_code=200
    )
