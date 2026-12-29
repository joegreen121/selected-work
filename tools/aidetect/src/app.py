"""Local web UI for the detector and the rewriter.

Usage
  python app.py            serve on http://127.0.0.1:8731 and open a browser
  python app.py --no-open  serve without opening a browser
  python app.py --port N

Nothing leaves the machine: the server binds to the loopback address only, and
there are no outbound requests. One implementation does the scoring (the same
modules the command line uses), so the browser cannot drift out of step with it.
"""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from detect import analyse, load_model
from humanize import deep_prompt, load_style, rewrite_sentence
from textprep import clean_stats, clean_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUI = os.path.join(ROOT, "gui")
PORT = 8731

MODEL = None
STYLE = None

MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
        ".js": "application/javascript; charset=utf-8", ".json": "application/json",
        ".ico": "image/x-icon", ".svg": "image/svg+xml"}

MAX_BODY = 4 * 1024 * 1024


def about():
    m = MODEL
    comb = m.get("combiner_head") or m["document_head"]
    ev = comb.get("eval", {}).get("test") or {}
    bands = m.get("document_bands", {})
    return {
        "built": m.get("built", ""),
        "human_words": int(m.get("corpus", {}).get("human_words", 0)),
        "ai_words": int(m.get("corpus", {}).get("ai_words", 0)),
        "human_sources": len(m.get("corpus", {}).get("human_sources", [])),
        "auc": ev.get("auc", 0.0),
        "human_fpr": bands.get("human_median", 0.0) or 0.0,
        "human_ceiling": bands.get("human_p95", 0.0),
        "ai_floor": bands.get("ai_p05", 0.0),
    }


def scan_payload(text, sensitivity="normal", rewrite=True):
    raw = text or ""
    cleaned = clean_text(raw)
    st = clean_stats(raw, cleaned)
    use = cleaned if cleaned.strip() else raw
    res = analyse(use, MODEL, sensitivity if sensitivity in
                  ("low", "normal", "high") else "normal")
    out = {
        "mode": res["mode"],
        "verdict": res["verdict"],
        "confidence": res["confidence"],
        "document_score": res["document_score"],
        "document_threshold": res["document_threshold"],
        "sentence_threshold": res["sentence_threshold"],
        "n_words": res["n_words"],
        "n_sentences": res["n_sentences"],
        "bands": res.get("bands", {}),
        "fingerprint": res.get("fingerprint", {}),
        "style_vs_human": res.get("style_vs_human", {}),
        "group_counts": res.get("group_counts", {}),
        "hygiene": "",
    }
    if st["words_in"] and st["fraction_kept"] < 0.98:
        out["hygiene"] = ("scored {} of {} words as prose; headings, captions, "
                          "reference lists and title pages were dropped".format(
                              st["words_kept"], st["words_in"]))
    rep = res.get("document_report")
    if rep:
        out["share_flagged_words"] = rep["share_flagged_words"]
        out["n_windows"] = rep["n_windows"]
        out["n_flagged_windows"] = sum(1 for w in rep["windows"] if w["flagged"])
        out["windows"] = [{"index": w["index"], "score": w["score"],
                           "flagged": w["flagged"], "n_words": w["n_words"],
                           "preview": w["text"][:180]}
                          for w in rep["windows"]]
    else:
        out["share_flagged_words"] = res["document_score"]
        out["n_windows"] = 1
        out["n_flagged_windows"] = 0
        out["windows"] = []

    flagged = []
    for s in res["flagged"][:60]:
        spans = []
        for r in s["reasons"]:
            for h in r["hits"]:
                spans.append([h["start"], h["end"]])
        item = {
            "text": s["text"], "score": s["score"], "n_words": s["n_words"],
            "spans": spans[:40],
            "reasons": [{"id": r["id"], "why": r["why"], "fix": r["fix"],
                         "group": r["group"], "lift": r["lift"],
                         "count": r["count"]}
                        for r in s["reasons"][:6]],
        }
        if rewrite:
            w = rewrite_sentence(s["text"], MODEL, STYLE, s["reasons"])
            item["rewrite"] = {
                "after": w["after"],
                "score_before": w["score_before"], "score_after": w["score_after"],
                "edits": w["edits"], "manual_fixes": w["manual_fixes"],
                "patterns_removed": w["patterns_removed"],
                "patterns_left": w["patterns_left"],
                "markers_before": w["markers_before"],
                "content_words_dropped": w["content_words_dropped"],
            }
        flagged.append(item)
    out["flagged"] = flagged
    hard = [{"before": f["text"]} for f in flagged
            if f.get("rewrite") and (f["rewrite"]["patterns_left"]
                                     or f["rewrite"]["manual_fixes"])]
    out["deep_prompt"] = deep_prompt(hard, STYLE) if hard else ""
    return out


class Handler(BaseHTTPRequestHandler):
    server_version = "aidetect/1.0"

    def log_message(self, fmt, *args):      # keep the console quiet
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._serve_file("index.html")
        if path == "/api/about":
            return self._send(200, json.dumps(about()))
        if path == "/api/style":
            rules = (STYLE or {}).get("rules", {})
            return self._send(200, json.dumps({
                "marker_rules": rules.get("marker_rules", {}),
                "n_pairs": rules.get("n_pairs_improved", 0),
                "profile": (STYLE or {}).get("profile", {}),
            }))
        name = os.path.basename(path)
        if name and os.path.exists(os.path.join(GUI, name)):
            return self._serve_file(name)
        return self._send(404, json.dumps({"error": "not found"}))

    def _serve_file(self, name):
        full = os.path.join(GUI, os.path.basename(name))
        if not os.path.isfile(full):
            return self._send(404, json.dumps({"error": "not found"}))
        ext = os.path.splitext(full)[1].lower()
        with open(full, "rb") as fh:
            data = fh.read()
        return self._send(200, data, MIME.get(ext, "application/octet-stream"))

    def do_POST(self):
        if self.path.split("?")[0] != "/api/scan":
            return self._send(404, json.dumps({"error": "not found"}))
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return self._send(413, json.dumps({"error": "body too large or empty"}))
        try:
            payload = json.loads(self.rfile.read(n).decode("utf-8", "replace"))
        except Exception:                                   # noqa: BLE001
            return self._send(400, json.dumps({"error": "bad json"}))
        try:
            out = scan_payload(payload.get("text", ""),
                               payload.get("sensitivity", "normal"),
                               bool(payload.get("rewrite", True)))
        except Exception as exc:                            # noqa: BLE001
            import traceback
            traceback.print_exc()
            return self._send(500, json.dumps({"error": str(exc)}))
        return self._send(200, json.dumps(out))


def already_running(port):
    """True if a checker is already serving on this port.

    The launcher is a double-click, so opening it twice must not end in a
    stack trace: the second run just brings the open page forward.
    """
    import socket
    s = socket.socket()
    s.settimeout(0.4)
    try:
        s.connect(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def main():
    global MODEL, STYLE
    args = sys.argv[1:]
    port = int(args[args.index("--port") + 1]) if "--port" in args else PORT
    url_only = "http://127.0.0.1:{}/".format(port)
    if already_running(port):
        print("AI text checker is already open at {}".format(url_only))
        if "--no-open" not in args:
            webbrowser.open(url_only)
        return 0
    print("loading model ...")
    MODEL = load_model()
    STYLE = load_style()
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = "http://127.0.0.1:{}/".format(port)
    print("AI text checker running at {}".format(url))
    print("close this window to stop it")
    if "--no-open" not in args:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
