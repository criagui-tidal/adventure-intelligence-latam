"""Loopback preview service for development. Single-process bounded cache."""
import argparse
import json
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .osm import transform
from .planner import plan

def service(data):
    cache = OrderedDict()
    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def reply(self,code,value):
            body = json.dumps(value,allow_nan=False).encode()
            self.send_response(code)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path=="/":
                page = (Path(__file__).parents[2]/"preview.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type","text/html; charset=utf-8")
                self.send_header("Content-Length",str(len(page)))
                self.send_header("X-Frame-Options","DENY")
                self.end_headers()
                self.wfile.write(page)
                return
            parts = self.path.strip("/").split("/")
            if parts==["health"]:
                return self.reply(200,{"status":"healthy"})
            if parts[:2]==["api","destinations"]:
                if len(parts)==2:
                    return self.reply(200,data["pois"])
                for p in data["pois"]:
                    if parts[2:]==[str(p["node"])]:
                        return self.reply(200,p)
            if parts[:2]==["api","routes"] and len(parts)>=3 and parts[2] in cache:
                item = cache[parts[2]]
                if len(parts)==3:
                    return self.reply(200,item)
                if parts[3:]==["geojson"]:
                    return self.reply(200,item["geojson"])
                if parts[3:]==["gpx"]:
                    return self.reply(409,{"error":"Unverified geometry"})
            self.reply(404,{"error":"Not found"})

        def do_POST(self):
            if self.path not in ("/api/routes/plan","/api/agents/chat"):
                return self.reply(404,{"error":"Not found"})
            try:
                length = int(self.headers.get("Content-Length","0"))
                if not 0<length<=8192 or self.headers.get_content_type()!="application/json":
                    return self.reply(400,{"error":"Expected bounded JSON"})
                item = plan(data,json.loads(self.rfile.read(length)))
            except (ValueError,RecursionError) as exc:
                return self.reply(422,{"error":str(exc)[:160]})
            cache[item["id"]] = item
            if len(cache)>64:
                cache.popitem(last=False)
            self.reply(200,{"mode":"offline-rules","route":item} if self.path.endswith("chat") else item)
    return Handler

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot",type=Path)
    parser.add_argument("--retrieved-at")
    args = parser.parse_args()
    path = args.snapshot or Path(__file__).parents[2]/"fixtures/pilot.json"
    if path.stat().st_size>8000000 or (args.snapshot and not args.retrieved_at):
        parser.error("Use a small export with --retrieved-at")
    data = transform(json.loads(path.read_text(encoding="utf8")),
        args.retrieved_at or "2025-01-01T00:00:00Z",args.snapshot is None)
    HTTPServer(("127.0.0.1",5056),service(data)).serve_forever()
